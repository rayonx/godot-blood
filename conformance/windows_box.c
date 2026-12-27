#include <windows.h>
#include <sddl.h>
#include <userenv.h>
#include <stdio.h>
#include <wchar.h>

#define CHECK(call) do { if (!(call)) { \
    fprintf(stderr, "windows_box: %s failed (Windows error %lu)\n", #call, GetLastError()); \
    return 1; \
} } while (0)

int WINAPI wWinMain(HINSTANCE instance, HINSTANCE previous, PWSTR name, int show) {
    PWSTR command = wcschr(name, L' ');
    if (command) *command++ = L'\0';

    SECURITY_CAPABILITIES sandbox = {0};
    HRESULT result = DeriveAppContainerSidFromAppContainerName(name, &sandbox.AppContainerSid);
    if (FAILED(result)) {
        fprintf(stderr, "windows_box: cannot derive AppContainer SID (0x%08lx)\n", (DWORD)result);
        return 1;
    }
    if (!command) {
        LPSTR sid;
        CHECK(ConvertSidToStringSidA(sandbox.AppContainerSid, &sid));
        puts(sid);
        LocalFree(sid);
        FreeSid(sandbox.AppContainerSid);
        return 0;
    }

    HANDLE job = CreateJobObjectW(NULL, NULL);
    CHECK(job);
    JOBOBJECT_EXTENDED_LIMIT_INFORMATION limits = {0};
    limits.BasicLimitInformation.LimitFlags = JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE | JOB_OBJECT_LIMIT_ACTIVE_PROCESS;
    limits.BasicLimitInformation.ActiveProcessLimit = 1;
    CHECK(SetInformationJobObject(job, JobObjectExtendedLimitInformation, &limits, sizeof(limits)));

    SECURITY_ATTRIBUTES inherit = {sizeof(inherit), NULL, TRUE};
    HANDLE input = CreateFileW(L"NUL", GENERIC_READ, FILE_SHARE_READ | FILE_SHARE_WRITE,
                               &inherit, OPEN_EXISTING, 0, NULL);
    CHECK(input != INVALID_HANDLE_VALUE);
    HANDLE output = GetStdHandle(STD_OUTPUT_HANDLE);
    HANDLE handles[] = {input, output};
    STARTUPINFOEXW startup = {0};
    startup.StartupInfo.cb = sizeof(startup);
    startup.StartupInfo.dwFlags = STARTF_USESTDHANDLES;
    startup.StartupInfo.hStdInput = input;
    startup.StartupInfo.hStdOutput = output;
    startup.StartupInfo.hStdError = output;

    SIZE_T size = 0;
    InitializeProcThreadAttributeList(NULL, 3, 0, &size);
    startup.lpAttributeList = LocalAlloc(LPTR, size);
    CHECK(startup.lpAttributeList);
    CHECK(InitializeProcThreadAttributeList(startup.lpAttributeList, 3, 0, &size));
    CHECK(UpdateProcThreadAttribute(startup.lpAttributeList, 0, PROC_THREAD_ATTRIBUTE_SECURITY_CAPABILITIES,
                                    &sandbox, sizeof(sandbox), NULL, NULL));
    CHECK(UpdateProcThreadAttribute(startup.lpAttributeList, 0, PROC_THREAD_ATTRIBUTE_JOB_LIST,
                                    &job, sizeof(job), NULL, NULL));
    CHECK(UpdateProcThreadAttribute(startup.lpAttributeList, 0, PROC_THREAD_ATTRIBUTE_HANDLE_LIST,
                                    handles, sizeof(handles), NULL, NULL));

    PROCESS_INFORMATION child;
    CHECK(CreateProcessW(NULL, command, NULL, NULL, TRUE, EXTENDED_STARTUPINFO_PRESENT,
                         NULL, NULL, &startup.StartupInfo, &child));
    DeleteProcThreadAttributeList(startup.lpAttributeList);
    LocalFree(startup.lpAttributeList);
    FreeSid(sandbox.AppContainerSid);
    CloseHandle(input);
    CloseHandle(child.hThread);
    CHECK(WaitForSingleObject(child.hProcess, INFINITE) == WAIT_OBJECT_0);
    DWORD code;
    CHECK(GetExitCodeProcess(child.hProcess, &code));
    CloseHandle(child.hProcess);
    CloseHandle(job);
    return (int)code;
}
