int main(void) {
    int sum = 0;
    for (int i = 0; i < 5; i = i + 1) {
        for (int j = 0; j < 5; j = j + 1) {
            if (j == 2) {
                continue;  // Skip j=2 in inner loop
            }
            if (j == 4) {
                break;  // Exit inner loop at j=4
            }
            sum = sum + 1;
        }
    }
    return sum;  // 5 iterations * 3 increments (j=0,1,3) = 15
}
