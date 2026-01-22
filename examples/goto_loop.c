int main(void) {
    int i;
    i = 0;
loop:
    if (i >= 5)
        goto end;
    i = i + 1;
    goto loop;
end:
    return i;
}
