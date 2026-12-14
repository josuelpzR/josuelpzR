clc; clear; close all;

% Número total de sujetos a procesar
num_sujetos = 28;

% Rutas relativas para la versión pública. Mantener los datos fuera de Git.
raiz = fileparts(mfilename('fullpath'));
carpeta_datos = fullfile(raiz, 'privado', '01_Pre');
carpeta_resultados = fullfile(raiz, 'privado', 'Resultados');
auxiliares = fullfile(raiz, 'funciones');
if isfolder(auxiliares)
    addpath(genpath(auxiliares));
end
necesarias = {'leernodo','TDDR_','parespordistanciayrho','GetExtinctions', ...
    'cwfnirs_calibrate','detect_wavelet_artifacts_fast','remove_step_offsets', ...
    'respuestahemodinamica','butter','filtfilt','tcdf'};
faltan = necesarias(cellfun(@(f) isempty(which(f)), necesarias));
if ~isempty(faltan)
    error('Faltan funciones en el path: %s', strjoin(faltan, ', '));
end
if ~isfolder(carpeta_datos)
    error('Falta la carpeta de entrada. Consulte README.md.');
end
if ~isfolder(carpeta_resultados)
    mkdir(carpeta_resultados);
end

for n = 1:num_sujetos
    % 1. Generar nombre de lectura
    filename = sprintf('Subj%03d_Sess001.snirf', n);
    rutaDatos = fullfile(carpeta_datos, filename);

    % Comprobar si el archivo existe antes de procesarlo para evitar errores de ejecución
    if isfile(rutaDatos)
        fprintf('\n======================================================\n');
        fprintf('Procesando datos del archivo: %s\n', filename);
        fprintf('======================================================\n');

        %% ---------------- 1) Paths y carga ----------------
        datos = cargarDatos(rutaDatos,'/');
        t = datos.nirs.data1.time;
        fs = 1/mean(diff(t));
        I_raw = datos.nirs.data1.dataTimeSeries;
        [nTime_total, nMeas] = size(I_raw);

        %% ---------------- 2) Preprocesado inicial ----------------
        I_tddr = TDDR_(I_raw, fs);
        medianWin_s = 0.4;
        medianWinSamples = max(1, round(medianWin_s * fs));
        I_med = movmedian(I_tddr, medianWinSamples,1,'Endpoints','shrink');

        %% ---------------- 3) Baseline ----------------
        baseline_seconds = 5;
        n0 = max(1, round(baseline_seconds * fs));
        I0 = median(I_med(1:n0,:),1);
        I0(I0<=0)=eps;
        I_med(I_med<=0)=eps;

        %% ---------------- 4) Construir pares y distancias ----------------
        wavelengthsVec = datos.nirs.probe.wavelengths(:)';
        shortThresh_mm = 10;
        maxPairDist_mm = 40;
        [pairs, rho_chan_mm, channels, measArr_fileorder] = ...
            parespordistanciayrho(datos, shortThresh_mm, maxPairDist_mm,'Units','mm','Plot',false);
        rho_chan_mm = rho_chan_mm(:)';
        rho_chan_cm = rho_chan_mm ./ 10;
        shortIdx = find(rho_chan_mm <= shortThresh_mm);
        longIdx  = find(rho_chan_mm > shortThresh_mm);
        nChan = numel(channels);
        nWl   = numel(wavelengthsVec);
        nTime = size(I_med,1);
        fprintf('Canales totales: %d. Shorts: %d ; Longs: %d\n',numel(rho_chan_mm),numel(shortIdx),numel(longIdx));

        %% ---------------- 5) Convertir a OD ----------------
        OD = -log(I_med ./ I0);

        %% ---------------- 6) Filtro Bandpass ----------------
        bpHP = 0.01;
        bpLP = 0.2;
        filterOrder = 4;
        nyq = fs/2;
        Wn = [bpHP bpLP] / nyq;
        [b,a] = butter(filterOrder,Wn,'bandpass');
        OD_filt = filtfilt(b,a,OD);

        %% ---------------- 7) Detrend ----------------
        OD_detr = detrend(OD_filt);

        %% ================= SCR MULTI-SHORT EN OD =================
        disp('Aplicando Short Channel Regression (multi-short) en OD...')
        OD_corr = OD_detr;
        N = size(OD_detr,1);
        onesN = ones(N,1);
        short_ml = [];
        for s = 1:length(shortIdx)
            short_ml = [short_ml channels(shortIdx(s)).ml_indices];
        end
        short_ml = unique(short_ml);
        Xshort = OD_detr(:,short_ml);
        for ch = 1:nChan
            if ismember(ch,shortIdx)
                continue
            end
            rows_long = channels(ch).ml_indices;
            for w = 1:nWl
                rowL = rows_long(w);
                yL = OD_detr(:,rowL);
                X = [Xshort onesN];
                beta = X \ yL;
                beta_short = beta(1:size(Xshort,2));
                y_corr = yL - Xshort * beta_short;
                OD_corr(:,rowL) = y_corr;
            end
        end
        disp('SCR finalizado.')

        %% ---------------- 8) Reconstruir intensidad ----------------
        I_scr = I0 .* exp(-OD_corr);
        I_proc = I_scr;

        %% ---------------- 9) Reordenar intensidad a 3D ----------------
        I_3D = zeros(nChan,nTime,nWl);
        I0_3D = zeros(nChan,nWl);
        for ch = 1:nChan
            rows = channels(ch).ml_indices;
            if isempty(rows)
                warning('Canal %d sin indices',ch)
                continue
            end
            wlIdxs = arrayfun(@(r) measArr_fileorder(r).wavelengthIndex, rows);
            [~,ord] = sort(wlIdxs,'ascend');
            rows_sorted = rows(ord);
            if numel(rows_sorted) ~= nWl
                if numel(rows_sorted) < nWl
                    rows_sorted = [rows_sorted repmat(rows_sorted(end),1,nWl-numel(rows_sorted))];
                end
            end
            for w = 1:nWl
                I_3D(ch,:,w) = I_proc(:,rows_sorted(w));
                I0_3D(ch,w) = I0(rows_sorted(w));
            end
        end

        %% ---------------- 10) Matriz de extinciones ----------------
        eps_mat = GetExtinctions(wavelengthsVec);

        %% ---------------- 11) Calibración CW-fNIRS ----------------
        [DeltaC_cal, S_est, G_est, OD_cal] = cwfnirs_calibrate( ...
            I_3D, I0_3D, eps_mat, rho_chan_cm, ...
            'Detrend', true, ...
            'RegLambda',1e-4, ...
            'BaselineSamples',n0);

        %% ---------------- 12) Ganancia ----------------
        gain_linear = exp(-mean(G_est,2));

        % Opcional: Puedes comentar esta figura si no quieres que aparezcan 28 gráficas de ganancia.
        % figure
        % plot(gain_linear,'LineWidth',1.2)
        % title('Ganancia efectiva por canal')
        % xlabel('Canal')
        % ylabel('Ganancia')
        % grid on
        % hold on
        % for k = 1:numel(shortIdx)
        %     xline(shortIdx(k),'y','LineWidth',2)
        % end

        %% ---------------- 13) Reconstruir OD calibrada ----------------
        OD_recon = zeros(nTime,nMeas);
        for ch = 1:nChan
            rows = channels(ch).ml_indices;
            wlIdxs = arrayfun(@(r) measArr_fileorder(r).wavelengthIndex, rows);
            [~,ord] = sort(wlIdxs,'ascend');
            rows_sorted = rows(ord);
            for w = 1:min(nWl,numel(rows_sorted))
                OD_recon(:,rows_sorted(w)) = reshape(OD_cal(ch,:,w),[nTime 1]);
            end
        end

        %% ---------------- 14) Obtener concentraciones ----------------
        conc_HbO_cal = reshape(DeltaC_cal(1,:,:),[nTime nChan]) * 1e6;
        conc_HbR_cal = reshape(DeltaC_cal(2,:,:),[nTime nChan]) * 1e6;
        conc_HbT_cal = conc_HbO_cal + conc_HbR_cal;

        %% ---------------- 15) Corrección Sato Wavelet ----------------
        disp('Detectando artefactos con wavelets...')
        conc_HbO_orig = conc_HbO_cal;
        conc_HbR_orig = conc_HbR_cal;
        conc_HbT_orig = conc_HbT_cal;
        escala_sato = 9;
        umbral_sato = 43;
        block_dur = 1;
        saltos_guardados = cell(nChan,1);
        for ch = 1:nChan
            senal_hbt = conc_HbT_orig(:,ch);
            res = detect_wavelet_artifacts_fast(senal_hbt,fs,block_dur,...
                'scale',escala_sato,'threshold',umbral_sato,...
                'scales',1:20,'padSec',1);
            blocksWithArtifact = find(res.artifactMask(:,1));
            if ~isempty(blocksWithArtifact)
                jumps_idx = floor(res.maxPos(blocksWithArtifact,1))+1;
                jumps_idx(isnan(jumps_idx))=[];
                jumps_idx = jumps_idx(jumps_idx < length(senal_hbt));
                if ~isempty(jumps_idx)
                    saltos_guardados{ch}=jumps_idx;
                    conc_HbO_cal(:,ch) = remove_step_offsets(conc_HbO_orig(:,ch),jumps_idx);
                    conc_HbR_cal(:,ch) = remove_step_offsets(conc_HbR_orig(:,ch),jumps_idx);
                    conc_HbT_cal(:,ch) = conc_HbO_cal(:,ch) + conc_HbR_cal(:,ch);
                end
            end
        end
        disp('Corrección Sato finalizada.')

        %% ---------------- 16) GLM ----------------
        nsample = nTime;
        if isfield(datos.nirs,'stim1') && isfield(datos.nirs,'stim2')

            % 1. Encontrar cuál tiene menos eventos para evitar el error de tamaño
            n_eventos = min(size(datos.nirs.stim1.data, 1), size(datos.nirs.stim2.data, 1));

            % 2. Extraer onsets y calcular duración solo para los pares completos
            stim_onset = datos.nirs.stim1.data(1:n_eventos, 1);
            stim_duration = datos.nirs.stim2.data(1:n_eventos, 1) - datos.nirs.stim1.data(1:n_eventos, 1);

            onsets = round(stim_onset*fs);
            durations = max(1,round(stim_duration*fs));
            st = zeros(nsample,1);

            for k=1:numel(onsets)
                on = min(max(1,onsets(k)),nsample);
                off = min(nsample,on+durations(k));
                st(on:off)=1;
            end
        else
            st=zeros(nsample,1);
        end
        HRF = respuestahemodinamica(30,fs);
        reg = conv(st,HRF,'same');
        dreg = [0; diff(reg)];
        X = [reg dreg ones(nsample,1)];
        Y = [conc_HbO_cal conc_HbR_cal];
        B = pinv(X)*Y;
        nChan = size(conc_HbO_cal,2);
        beta_HbO = B(1,1:nChan);
        beta_HbR = B(1,nChan+1:end);

        %% ---------------- 18) Estadística GLM ----------------
        disp('Calculando estadística GLM...')
        Y_hat = X * B;
        Res   = Y - Y_hat;
        [nSample,nReg] = size(X);
        nSignals = size(Y,2);
        t_stats = zeros(size(B));
        p_values = zeros(size(B));
        XtX_inv = pinv(X'*X);

        for s = 1:nSignals
            sigma2 = sum(Res(:,s).^2) / (nSample - nReg);
            CovB = sigma2 * XtX_inv;
            se = sqrt(diag(CovB));
            t_stats(:,s) = B(:,s) ./ se;
        end

        df = nSample - nReg;
        p_values = 2 * (1 - tcdf(abs(t_stats),df));
        p_HbO = p_values(1,1:nChan);
        p_HbR = p_values(1,nChan+1:end);
        t_HbO = t_stats(1,1:nChan);
        t_HbR = t_stats(1,nChan+1:end);

        % (Secciones de visualización comentadas o activas según lo que necesites ver en vivo)
        % ...

        %% ---------------- GUARDADO DE RESULTADOS ----------------
        % Empaquetar los datos que vas a necesitar en el futuro
        resultados = struct();
        resultados.sujeto_id = sprintf('Subj%03d', n);
        resultados.t = t; % vector de tiempo
        resultados.conc_HbO_cal = conc_HbO_cal;
        resultados.conc_HbR_cal = conc_HbR_cal;
        resultados.beta_HbO = beta_HbO;
        resultados.beta_HbR = beta_HbR;
        resultados.t_stats_HbO = t_HbO;
        resultados.t_stats_HbR = t_HbR;
        resultados.p_values_HbO = p_HbO;
        resultados.p_values_HbR = p_HbR;
        resultados.t_stats_matriz = t_stats; % Matriz combinada original

        % Generar el nombre y ruta de guardado para este sujeto
        nombre_guardado = sprintf('Resultados_Subj%03d.mat', n);
        ruta_guardado = fullfile(carpeta_resultados, nombre_guardado);

        % Guardar la estructura "resultados" en su archivo individual
        save(ruta_guardado, 'resultados');
        fprintf('Guardado exitosamente: %s\n', nombre_guardado);

    else
        fprintf('Advertencia: Archivo no encontrado - %s\n', rutaDatos);
    end
end

%% ---------------- Función local ----------------
function datos = cargarDatos(filepath,nodo)
    dataInfo = h5info(filepath);
    datos = leernodo(dataInfo,filepath,nodo);
end
