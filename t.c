#include <stdlib.h>
#include <unistd.h>

/* Toy target: crashes only when the input starts with "bug!" */
int main() {
  char s[10] = {0};
  read(0, s, 9);
  if (s[0]=='b')
    if (s[1]=='u')
      if (s[2]=='g')
        if (s[3]=='!')
          abort();
  return 0;
}
