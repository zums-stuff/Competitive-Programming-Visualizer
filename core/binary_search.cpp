#include "logger.hpp"

int main() {
    Logger logger("trace.txt");
    std::vector<int> arr = {1, 3, 5, 7, 9, 11, 13, 15};
    logger.init_array(arr);

    int low = 0, high = arr.size() - 1, target = 11;
    
    while(low <= high) {
        int mid = low + (high - low) / 2;
        logger.update_pointer("low", low);
        logger.update_pointer("high", high);
        logger.update_pointer("mid", mid);
        
        if(arr[mid] == target) break;
        if(arr[mid] < target) low = mid + 1;
        else high = mid - 1;
    }
    return 0;
}
