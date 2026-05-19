#include <iostream>
#include <vector>
using namespace std;

int main() {
    int n = 4;
    // @viz graph adj
    vector<vector<int>> adj(n);
    
    // Aristas: (0-1), (0-2), (2-3)
    adj[0].push_back(1);
    adj[1].push_back(0);
    
    adj[0].push_back(2);
    adj[2].push_back(0);
    
    adj[2].push_back(3);
    adj[3].push_back(2);
    
    return 0;
}