Attribute VB_Name = "Modulo2"
Option Explicit
Sub convmays()
Dim rgColA As Range
Set rgColA = Range("b4:v9")
Dim rg As Range
For Each rg In rgColA.Cells
rg.Value = UCase(rg.Text)
Next
End Sub
