Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")

baseDir = fso.GetParentFolderName(WScript.ScriptFullName)
batPath = fso.BuildPath(baseDir, "stop_hotkey.bat")

If fso.FileExists(batPath) Then
    shell.CurrentDirectory = baseDir
    rc = shell.Run("cmd.exe /c " & Chr(34) & batPath & Chr(34), 0, True)
    If rc = 0 Then
        MsgBox "Stop command completed." & vbCrLf & vbCrLf & "No files in this folder were deleted.", 64, "Stop Complete"
    Else
        MsgBox "Stop script failed. Exit code: " & rc, 16, "Stop Failed"
    End If
Else
    MsgBox "stop_hotkey.bat not found:" & vbCrLf & batPath, 16, "Stop Failed"
End If
