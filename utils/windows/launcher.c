#include <windows.h>
#include <wchar.h>

int WINAPI wWinMain(HINSTANCE instance, HINSTANCE previous, PWSTR args, int show)
{
    wchar_t path[32768];
    DWORD length = GetModuleFileNameW(NULL, path, ARRAYSIZE(path));
    if (!length || length >= ARRAYSIZE(path))
        goto failed;
    *wcsrchr(path, L'\\') = L'\0';
    if (!SetCurrentDirectoryW(path))
        goto failed;

    SetEnvironmentVariableW(L"PYTHONHOME", NULL);
    SetEnvironmentVariableW(L"PYTHONPATH", NULL);
    SetEnvironmentVariableW(L"PYTHONNOUSERSITE", L"1");
    SetEnvironmentVariableW(L"PYTHONUTF8", L"1");
    SetEnvironmentVariableW(L"MINOTAURUS_SOFTWARE", L"1");

    STARTUPINFOW startup = { .cb = sizeof(startup) };
    PROCESS_INFORMATION process;
    wchar_t command[] = L"runtime\\bin\\pythonw.exe minotaurus.py";
    if (!CreateProcessW(L"runtime\\bin\\pythonw.exe", command, NULL, NULL,
                        FALSE, 0, NULL, NULL, &startup, &process))
        goto failed;
    CloseHandle(process.hThread);
    WaitForSingleObject(process.hProcess, INFINITE);
    DWORD code = 1;
    GetExitCodeProcess(process.hProcess, &code);
    CloseHandle(process.hProcess);
    if (!code)
        return 0;

failed:
    MessageBoxW(NULL, L"Extract the entire folder and run run.bat for diagnostics.",
                L"Minotaurus", MB_ICONERROR);
    return 1;
}
