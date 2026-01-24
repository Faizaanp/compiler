int main(void) {
    int x = 1;
    int y = 2;
    int result = 0;
    
    switch (x) {
        case 1:
            switch (y) {
                case 1:
                    result = 11;
                    break;
                case 2:
                    result = 12;
                    break;
            }
            break;
        case 2:
            result = 20;
            break;
    }
    
    return result;  // Should return 12
}
