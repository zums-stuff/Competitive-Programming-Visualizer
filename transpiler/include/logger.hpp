#ifndef VISUALIZER_LOGGER_HPP
#define VISUALIZER_LOGGER_HPP

#include <iostream>
#include <vector>
#include <fstream>
#include <string>

class Logger {
    std::ofstream file;
public:
    Logger(std::string filename) { 
        // Abre el archivo en modo escritura (sobrescribe si ya existe)
        file.open(filename); 
    }
    
    ~Logger() {
        // Asegura que el archivo se guarde en disco al destruir el objeto
        if(file.is_open()) {
            file.close();
        }
    }
    
    void init_array(const std::vector<int>& arr) {
        file << "INITIALIZE ";
        for(int x : arr) file << x << " ";
        file << "\n";
    }

    void update_pointer(std::string name, int idx) {
        file << "UPDATE_POINTER " << name << " " << idx << "\n";
    }

    void set_target(int target) {
        file << "SET_TARGET " << target << "\n";
    }

    void found(int idx) {
        file << "FOUND " << idx << "\n";
    }

    void update_line(int line_number) {
        file << "LINE " << line_number << "\n";
    }
};

#endif
