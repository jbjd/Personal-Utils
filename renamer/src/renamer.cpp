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

    wstring search_query(fs::current_path().wstring());
    const wchar_t last_char = search_query.back();
    if (last_char != L'/' && last_char != L'\\') {
        search_query += L'\\';
    }
    wstring originalPath(search_query);
    search_query += fuzzySearch;

    std::vector<wstring> toRename;
    struct _WIN32_FIND_DATAW data;

    std::wcout << L"Checking if path is valid...\n\n";

    HANDLE file_handle = FindFirstFileExW(
        search_query.c_str(),
        FindExInfoBasic,
        &data,
        FindExSearchNameMatch,
        NULL,
        FIND_FIRST_EX_LARGE_FETCH);

    if (file_handle == INVALID_HANDLE_VALUE) {
        const DWORD error_code = GetLastError();
        if (error_code != 2) {
            std::wcout << L"Error accessing path " << originalPath << "\nLast error code: " << error_code << std::endl;
            return error_code;
        } else {
            std::wcout << L"No files found in " << originalPath << std::endl;
            goto end;
        }
    }

    do {
        if ((data.dwFileAttributes & FILE_ATTRIBUTE_DIRECTORY) == 0) {
            toRename.push_back(wstring(data.cFileName));
        }
    } while (FindNextFileW(file_handle, &data));

    {
        std::wcout << L"Found " << toRename.size() << L" files, are you sure you want to rename? (y/n)\n";
        std::string response;
        std::cin >> response;
        if (response != "y" && response != "Y") {
            std::wcout << L"Exiting..." << std::endl;
            exit(0);
        }
        std::wcout << L"Renaming...\n";
    }

    sort(toRename.begin(), toRename.end(), [](wstring &a, wstring &b) { return StrCmpLogicalW(a.c_str(), b.c_str()) == -1; });

    // TODO: This was a quick fix to make it work. Refactor to remove duplication
    for (wstring file : toRename) {
        wstring original_full_path = originalPath + file;
        // construct new name without extention
        wstring tmpName = original_full_path + L".tmp";

        if (_wrename(original_full_path.c_str(), tmpName.c_str())) {
            std::wcout << L"Failed while renaming files to temp names" << L'\n';
            exit(1);
        }
    }

    for (wstring file : toRename) {
        wstring original_full_path = originalPath + file;
        wstring tmpName = original_full_path + L".tmp";
        // construct new name without extention
        wstring newFullName = originalPath + argv[1] + std::to_wstring(startCount);
        ++startCount;
        // get file extension
        size_t extLocation = file.find_last_of('.');
        if (extLocation != wstring::npos) {
            newFullName += file.substr(extLocation);
        }

        if (_wrename(tmpName.c_str(), newFullName.c_str())) {
            std::wcout << L"Failed to rename file " << original_full_path << L" to " << newFullName << L'\n';
        } else {
            std::wcout << L"Renamed file " << original_full_path << L" to " << newFullName << L'\n';
        }
    }
    std::wcout << L"\nFinished" << std::endl;

end:
    return 0;
}
