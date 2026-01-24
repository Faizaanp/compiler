int main(void) {
    int x = 1;
    
    switch (x) {
        default:
            x = 1;
            break;
        default:  // Error: duplicate default
            x = 2;
    }
    
    return x;
}
