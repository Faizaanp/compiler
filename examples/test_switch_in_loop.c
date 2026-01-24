int main(void) {
    int sum = 0;
    
    for (int i = 0; i < 5; i = i + 1) {
        switch (i) {
            case 0:
                sum = sum + 1;
                break;
            case 2:
                sum = sum + 10;
                break;
            case 4:
                sum = sum + 100;
                break;
            default:
                sum = sum + 1000;
        }
    }
    
    return sum;  // 1 + 1000 + 10 + 1000 + 100 = 2111
}
