int main(void) {
    int x;
    x = 2;
    if (x == 1)
        goto label_one;
    if (x == 2)
        goto label_two;
    return 99;
label_one:
    return 1;
label_two:
    return 2;
}
