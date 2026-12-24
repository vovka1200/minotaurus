// Windows Script Host launches the existing GUI without a console.
var shell = new ActiveXObject("WScript.Shell");
var files = new ActiveXObject("Scripting.FileSystemObject");
var dir = files.GetParentFolderName(WScript.ScriptFullName);
shell.CurrentDirectory = dir;

var result = 1;
try {
    result = shell.Run('%ComSpec% /d /s /c "set MINOTAURUS_HIDDEN=1&& .\\run.bat"', 0, true);
} catch (error) {
    // Report launch failures and missing dependencies in the same dialog.
}
if (result !== 0) {
    shell.Popup("Minotaurus could not start or closed with an error. Open run.bat to check dependencies and see details.", 0, "Minotaurus", 16);
}
WScript.Quit(result);
