#include<bits/stdc++.h>

int main() {
    // 1. Inicialización de datos
    std::vector<int> arr = {5, 3, 12, 9, 3426, 90};
    sort(arr.begin(), arr.end());
    int target = 1e9;

    // 2. Definición de punteros
    int low = 0;
    int high = arr.size() - 1;
    int found_index = -1;

    // 3. Lógica de Búsqueda Binaria
    while (low <= high) {
        // Prevenir overflow en arreglos muy grandes
        int mid = low + (high - low) / 2;

        if (arr[mid] == target) {
            found_index = mid;
            break; // Elemento encontrado
        }
        
        if (arr[mid] < target) {
            low = mid + 1; // Descartar mitad izquierda
        } else {
            high = mid - 1; // Descartar mitad derecha
        }
    }

    // Opcional: Imprimir el resultado en consola estándar
    if (found_index != -1) {
        std::cout << "Elemento encontrado en el indice: " << found_index << std::endl;
    } else {
        std::cout << "Elemento no encontrado." << std::endl;
    }

    return 0;
}
