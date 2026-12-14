Attribute VB_Name = "Modulo7"
Option Explicit

Sub guardar()
'
' guardar Macro
'

'
    Sheets("Datos").Select
    ActiveWindow.ScrollColumn = 15
    ActiveWindow.ScrollColumn = 12
    ActiveWindow.ScrollColumn = 9
    ActiveWindow.ScrollColumn = 5
    ActiveWindow.ScrollColumn = 3
    ActiveWindow.ScrollColumn = 2
    ActiveWindow.ScrollColumn = 1
    Rows("4:4").Select
    Selection.Insert Shift:=xlDown, CopyOrigin:=xlFormatFromRightOrBelow
    Sheets("Registro").Select
    Range("C6:C35").Select
    Selection.Copy
    Sheets("Datos").Select
    Range("A4").Select
    Selection.PasteSpecial Paste:=xlPasteValues, Operation:=xlNone, SkipBlanks _
        :=False, Transpose:=True
    Sheets("Registro").Select
    Application.CutCopyMode = False
    ActiveWindow.SmallScroll Down:=-9
    Range("F1").Select
End Sub
Sub limpiar()
'
' limpiar Macro
'

'
    Range("F1").Select
    Selection.ClearContents
    ActiveWindow.SmallScroll Down:=36
    Range("A38:F50").Select
    Selection.ClearContents
    ActiveWindow.SmallScroll Down:=-42
    Range("F1").Select
End Sub
