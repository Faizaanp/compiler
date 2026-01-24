int main(void) {
    int x = 1;
    int y = 1;
    int result = 0;
    
    switch (x) {
        if (y) {
            case 1:
                result = 42;
                break;
        }
        default:
            result = 99;
    }
    
    return result;  // Should return 42
}
