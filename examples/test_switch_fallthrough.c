int main(void) {
    int x = 2;
    int result = 0;
    
    switch (x) {
        case 1:
            result = result + 1;  // Fallthrough
        case 2:
            result = result + 10;  // Fallthrough
        case 3:
            result = result + 100;
            break;
        default:
            result = 999;
    }
    
    return result;  // x=2: 0 + 10 + 100 = 110
}
