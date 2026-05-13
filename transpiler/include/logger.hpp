#ifndef VISUALIZER_LOGGER_HPP
#define VISUALIZER_LOGGER_HPP

#include <iostream>
#include <vector>
#include <fstream>
#include <string>
#include <algorithm>

class Logger {
    std::ofstream file;
    std::vector<std::vector<std::string>> scope_stack;

public:
    // Estructura RAII para manejo automático de ámbitos
    struct ScopeGuard {
        Logger& logger;
        ScopeGuard(Logger& l) : logger(l) { logger.enter_scope(); }
        ~ScopeGuard() { logger.exit_scope(); }
    };

    Logger(std::string filename) { 
        file.open(filename); 
        enter_scope(); 
    }

    ~Logger() {
        while(!scope_stack.empty()) exit_scope();
        if(file.is_open()) file.close();
    }

    void enter_scope() {
        scope_stack.push_back({});
    }

    void exit_scope() {
        if (scope_stack.empty()) return;
        for (const auto& var_name : scope_stack.back()) {
            file << "REMOVE_VAR " << var_name << "\n";
        }
        scope_stack.pop_back();
    }

    template <typename T>
    void update_variable(std::string name, T val) {
        bool exists = false;
        for(const auto& scope : scope_stack) {
            if(std::find(scope.begin(), scope.end(), name) != scope.end()) {
                exists = true; break;
            }
        }
        if(!exists && !scope_stack.empty()) scope_stack.back().push_back(name);

        if constexpr (std::is_arithmetic_v<T>) {
            file << "UPDATE_VAR " << name << " " << val << "\n";
        }
    }

    void init_array(const std::vector<int>& arr) {
        file << "INITIALIZE ";
        for(int x : arr) file << x << " ";
        file << "\n";
    }

    template <typename T>
    void log_message(T msg) { file << "MESSAGE " << msg << "\n"; }
    void found(int idx) { file << "FOUND " << idx << "\n"; }
    void update_line(int line_number) { file << "LINE " << line_number << "\n"; }
};

#endif
