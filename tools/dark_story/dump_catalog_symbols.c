/* Host-only uncompressed catalogue oracle, using the existing text encoder's
 * parser and symbol conversion, but not its Huffman archive generation. */
#include "../ags-text/text.h"
int main(int argc, char **argv) {
    startTool(argc, argv, "dump_catalog_symbols CATALOG.po");
    if (argc != 2) return 2;
    Catalog c = readCatalog(argv[1]);
    encodeCatalog(&c, NULL);
    printf("alphabet\t%zu\n", c.alphabet);
    for (size_t i = 0; i < c.count; i++) {
        const Message *m = &c.messages[i];
        printf("%s\t%d\t%s\t", m->id, m->null, m->name);
        for (size_t j = 0; j < m->symbols.len; j += 2)
            printf("%04x", read16(m->symbols.data + j));
        putchar('\n');
    }
    freeCatalog(&c);
    return 0;
}
