// Name: Tanjim Ahmed Al Zabeer
// SSID: 1954925
// Assignment #: 1
// Submission Date: 9/29/2024
//
// Description: A program to encrypt and decrypt a message using a shift cipher
// The plaintext message must only contain lowercase alpha and digits 0-9
//
// command line arguments:
// -p theplaintextmessage1 - the plaintext (p) message to be encrypted
// -c PDALH7EJPATPIAOO7CA@ - the cipher (c) text to be decrypted
// -k 9                    - the key (k) shift value
// -e                      - the option to encrypt (e)
// -d                      - the option to decrypt (d)

#include <algorithm>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <string>

char codebook[] = {
    'z', 'Z', 'y', 'Y', 'x', 'X', 'w', 'W', 'v', 'V', 'u', 'U', 't', 'T', 's', 'S', 'r', 'R', 'q', 'Q',
    'p', 'P', 'o', 'O', 'n', 'N', 'm', 'M', 'l', 'L', 'k', 'K', 'j', 'J', 'i', 'I', 'h', 'H', 'g', 'G',
    'f', 'F', 'e', 'E', 'd', 'D', 'c', 'C', 'b', 'B', 'a', 'A', '0', '1', '2', '3', '4', '5', '6', '7',
    '8', '9', '@', ']'
};
const size_t CBL = sizeof(codebook) / sizeof(char);

std::string encrypt_message(const std::string& msg, int shift_key) {
    std::string encrypted_msg = msg;
    for (char& c : encrypted_msg) {
        auto it = std::find(std::begin(codebook), std::end(codebook), c);
        if (it != std::end(codebook)) {
            size_t pos = std::distance(std::begin(codebook), it);
            c = codebook[(pos + shift_key) % CBL];
        }
    }
    return encrypted_msg;
}

std::string decrypt_message(const std::string& msg, int shift_key) {
    std::string decrypted_msg = msg;
    for (char& c : decrypted_msg) {
        auto it = std::find(std::begin(codebook), std::end(codebook), c);
        if (it != std::end(codebook)) {
            size_t pos = std::distance(std::begin(codebook), it);
            int new_pos = (pos - shift_key) % CBL;
            if (new_pos < 0) {
                new_pos += static_cast<int>(CBL);
            }
            c = codebook[new_pos];
        }
    }
    return decrypted_msg;
}

int main(int argc, char* argv[]) {
    if (argc < 6) {
        std::cerr << "Error: Not enough command line arguments.\n";
        std::cerr << "Usage: " << argv[0] << " -p <plaintext> or -c <ciphertext> -k <shift key> -e or -d\n";
        return -1;
    }

    std::string msg;
    int shift_key = 0;
    bool encrypt = false;
    bool decrypt = false;

    for (int i = 1; i < argc; ++i) {
        if (std::strcmp(argv[i], "-p") == 0) {
            if (i + 1 < argc) {
                msg = argv[++i];
            } else {
                std::cerr << "Error: Missing plaintext value.\n";
                return -1;
            }
        } else if (std::strcmp(argv[i], "-c") == 0) {
            if (i + 1 < argc) {
                msg = argv[++i];
            } else {
                std::cerr << "Error: Missing ciphertext value.\n";
                return -1;
            }
        } else if (std::strcmp(argv[i], "-k") == 0) {
            if (i + 1 < argc) {
                shift_key = std::atoi(argv[++i]);
            } else {
                std::cerr << "Error: Missing shift key value.\n";
                return -1;
            }
        } else if (std::strcmp(argv[i], "-e") == 0) {
            encrypt = true;
        } else if (std::strcmp(argv[i], "-d") == 0) {
            decrypt = true;
        }
    }

    if (encrypt && decrypt) {
        std::cerr << "Error: Cannot select both encryption and decryption.\n";
        return -1;
    }

    if (encrypt) {
        std::cout << "Encrypted message: " << encrypt_message(msg, shift_key) << std::endl;
    } else if (decrypt) {
        std::cout << "Decrypted message: " << decrypt_message(msg, shift_key) << std::endl;
    } else {
        std::cerr << "Error: You must specify either encryption (-e) or decryption (-d).\n";
        return -1;
    }

    return 0;
}
