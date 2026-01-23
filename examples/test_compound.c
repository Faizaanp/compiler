int main(void) {
    int x;
    x = 1;
    {
        int x;
        x = 2;
        if (x > 1) {
            x = 3;
            int x;
            x = 4;
        }
        return x;
    }
    return x;
}
