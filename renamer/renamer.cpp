#include <bits/stdc++.h>
#include <filesystem>
#include <iostream>
#include <shlwapi.h>
#include <string>
#include <vector>

int wmain(int argc, wchar_t **argv) {
    using std::wstring;
    namespace fs = std::filesystem;

    if (argc < 2) {
        std::wcout << L"Renames all files in provided directory like so: name1, name2, name3...\n"
                   << L"Run with inputs of a new file name\n"
                   << L"An optional second input is the number to start at. Defaults to 1 "
                   << L"And an optional third input of a fuzzy search term like test*.txt to search with"
                   << std::endl;
        exit(0);
    }
    int startCount;
    wstring fuzzySearch = argc > 3 ? argv[3] : L"*.*";
    if (argc > 2) {
        for (int i = 0; argv[2][i] != 0; ++i) {
            if (!iswdigit(argv[2][i])) {
                std::wcerr << L"Invalid number provided to third argument" << std::endl;
                exit(1);
            }
        }
        wchar_t *end;
        startCount = wcstol(argv[2], &end, 10);
    } else {
        startCount = 1;
    }

    wstring dirPath(fs::current_path().wstring());
    const wchar_t last_char = dirPath.back();
    if (last_char != L'/' && last_char != L'\\') {
        dirPath += L'/';
    }
    wstring originalPath(dirPath);
    dirPath += fuzzySearch;

    std::vector<wstring> toRename;
    struct _WIN32_FIND_DATAW dirData;

    std::wcout << L"Checking if path is valid...\n\n";

    HANDLE fileHandle = FindFirstFileW(dirPath.c_str(), &dirData);
    if (fileHandle == INVALID_HANDLE_VALUE) {
        std::wcout << L"Error accessing path " << dirPath << "\nLast error code: " << GetLastError() << std::endl;
        exit(1);
    }

    do {
        if ((dirData.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) == 0) {
            toRename.push_back(wstring(dirData.cFileName));
        }
    } while (FindNextFileW(fileHandle, &dirData));

    sort(toRename.begin(), toRename.end(), [](wstring &a, wstring &b) { return StrCmpLogicalW(a.c_str(), b.c_str()) == -1; });

    std::wcout << L"Found " << toRename.size() << L" files, are you sure you want to rename? (y/n)\n";
    std::string response;
    std::cin >> response;
    if (response != "y" && response != "Y") {
        std::wcout << L"Exiting..." << std::endl;
        exit(0);
    }
    std::cout << L"Renaming...\n";

    for (wstring file : toRename) {
        wstring original_full_path = originalPath + file;
        // construct new name without extention
        wstring newFullName = originalPath + argv[1] + std::to_wstring(startCount);
        // get file extension
        size_t extLocation = file.find_last_of('.');
        if (extLocation != wstring::npos) {
            newFullName += file.substr(extLocation);
        }

        if (_wrename(original_full_path.c_str(), newFullName.c_str())) {
            std::wcout << L"Failed to rename file " << original_full_path << L'\n';
        } else {
            std::wcout << L"Renamed file " << original_full_path << L" To " << newFullName << L'\n';
            ++startCount;
        }
    }
    std::wcout << L"\nFinished" << std::endl;

    return 0;
}
