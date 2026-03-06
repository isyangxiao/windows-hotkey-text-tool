Set fso = CreateObject("Scripting.FileSystemObject")
Set shell = CreateObject("WScript.Shell")

baseDir = fso.GetParentFolderName(WScript.ScriptFullName)
shell.CurrentDirectory = baseDir

runnerPath = fso.BuildPath(baseDir, "python\run_python.py")
scriptPath = fso.BuildPath(baseDir, "hotkey_printer.py")
pywPath = fso.BuildPath(baseDir, "python\pythonw.exe")
pyPath = fso.BuildPath(baseDir, "python\python.exe")

If Not fso.FileExists(runnerPath) Then
    MsgBox "未找到运行器文件:" & vbCrLf & runnerPath, 16, "启动失败"
    WScript.Quit 1
End If

If Not fso.FileExists(scriptPath) Then
    MsgBox "未找到目标脚本:" & vbCrLf & scriptPath, 16, "启动失败"
    WScript.Quit 1
End If

If fso.FileExists(pywPath) Then
    shell.Run Chr(34) & pywPath & Chr(34) & " " & Chr(34) & runnerPath & Chr(34) & " " & Chr(34) & scriptPath & Chr(34), 0, False
ElseIf fso.FileExists(pyPath) Then
    shell.Run Chr(34) & pyPath & Chr(34) & " " & Chr(34) & runnerPath & Chr(34) & " " & Chr(34) & scriptPath & Chr(34), 0, False
Else
    MsgBox "未找到便携 Python 解释器:" & vbCrLf & pywPath & vbCrLf & pyPath, 16, "启动失败"
    WScript.Quit 1
End If
