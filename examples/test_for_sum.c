int main(void) {
    int sum = 0;
    for (int i = 0; i < 10; i = i + 1) {
        if (i % 2 == 0) {
            continue;  // Skip even numbers
        }
        if (i == 7) {
            break;  // Stop at 7
        }
        sum = sum + i;  // Add odd numbers: 1, 3, 5
    }
    return sum;  // Should return 1 + 3 + 5 = 9
}
