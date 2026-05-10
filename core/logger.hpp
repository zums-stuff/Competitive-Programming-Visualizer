#include <iostream>
#include <vector>
#include <fstream>

class Logger {
    std::ofstream file;
public:
    Logger(std::string filename) { file.open(filename); }
    
    void init_array(const std::vector<int>& arr) {
        file << "INITIALIZE ";
        for(int x : arr) file << x << " ";
        file << "\n";
    }

    void update_pointer(std::string name, int idx) {
        file << "UPDATE_POINTER " << name << " " << idx << "\n";
    }
};
