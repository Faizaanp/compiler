int main(void) {
    int i = 0;
    int sum = 0;
    do {
        i = i + 1;
        if (i % 2 == 0) {
            continue;
        }
        if (i == 7) {
            break;
        }
        sum = sum + i;
    } while (i < 10);
    return sum;  // Should return 1 + 3 + 5 = 9
}
