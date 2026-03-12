#ifndef MATRIX_H
#define MATRIX_H

#include <cstddef>

// Function to compute the dot product between two 1D arrays of numbers.
inline int dot(const int a[], const int b[], int length) {
    int result = 0;
    for (int i = 0; i < length; ++i) {
        result += a[i] * b[i];
    }
    return result;
}

// Function to compute the cross product between two 1D arrays of length 3.
inline bool cross(const int a[], const int b[], int c[], int length = 3) {
    if (length != 3) {
        return false;
    }
    c[0] = a[1] * b[2] - a[2] * b[1];
    c[1] = a[2] * b[0] - a[0] * b[2];
    c[2] = a[0] * b[1] - a[1] * b[0];
    return true;
}

// Function to compute the prefix sum of a 1D array.
inline void prefix_sum(const int A[], int S[], int size) {
    if (size <= 0) {
        return;
    }

    S[0] = A[0];
    for (int i = 1; i < size; ++i) {
        S[i] = S[i - 1] + A[i];
    }
}

// Function to compute the diagonal of a square matrix (size 2 or 3).
inline void diagonal(const int matrix[][3], int diagonal_values[], int size) {
    for (int i = 0; i < size; ++i) {
        diagonal_values[i] = matrix[i][i];
    }
}

// Function to check if a matrix is symmetric (supports different sizes).
template <std::size_t rows, std::size_t cols>
inline bool symmetric(const int (&matrix)[rows][cols]) {
    if (rows != cols) {
        return false;
    }

    for (std::size_t i = 0; i < rows; ++i) {
        for (std::size_t j = i + 1; j < cols; ++j) {
            if (matrix[i][j] != matrix[j][i]) {
                return false;
            }
        }
    }
    return true;
}

// Function to multiply two matrices element-wise (Hadamard product).
inline void multiply(const int A[][3], const int B[][3], int C[][3], int r, int c) {
    for (int i = 0; i < r; ++i) {
        for (int j = 0; j < c; ++j) {
            C[i][j] = A[i][j] * B[i][j];
        }
    }
}

#endif  // MATRIX_H
