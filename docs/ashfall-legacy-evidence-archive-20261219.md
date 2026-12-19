# Archived Xian evidence — 2026-12-19

The three historical evidence files below exceed the repository's existing 3,000,000-byte development-validation ceiling. Their original bytes remain in the immutable commit `5b286529bff09485bbf9c3f423390f42c47f54bc`, explicitly retained by branch `archive/pre-emergency-storage-20261219`. Only these three files are removed from the active checkout. No evidence is re-encoded, no history is rewritten, no verification result or acceptance state is changed. The storage guard is unchanged.

| Original path / immutable source | Bytes | Git blob SHA | SHA-256 |
|---|---:|---|---|
| [docs/round427-evidence/xian-cinematic.json](https://github.com/YubelPhoenix/alchemy/blob/5b286529bff09485bbf9c3f423390f42c47f54bc/docs/round427-evidence/xian-cinematic.json) | 4159886 | `afa84689e9955b8cf5b2af71234274f421310c81` | `2a0a549d04dc25b7a4c65a62f79dfba8089ccc0048ac58eabbeb3b7526b4cd8b` |
| [docs/round428-evidence/xian-aligned-cinematic.json](https://github.com/YubelPhoenix/alchemy/blob/5b286529bff09485bbf9c3f423390f42c47f54bc/docs/round428-evidence/xian-aligned-cinematic.json) | 5555743 | `69fcc9f6a98e077b4602ae8dce547f269255afca` | `aefd578f4db126e41ba42a527befec7a07db1fe90702a2217113c2032ea573d8` |
| [docs/round439-evidence/R439-native-xian.gif](https://github.com/YubelPhoenix/alchemy/blob/5b286529bff09485bbf9c3f423390f42c47f54bc/docs/round439-evidence/R439-native-xian.gif) | 4767901 | `bff50b901f574b1b3f7d45960cbc48ddaa8d5d3b` | `6ae768fbcfe5bf0702b785405aa45e68736aa0b58fbfd942e8b8b70b9d0507ca` |

## Recovery outside the tracked checkout

From a full clone that contains the pinned commit (fetch the archive branch if needed):

```sh
mkdir -p ../ashfall-xian-evidence
git show 5b286529bff09485bbf9c3f423390f42c47f54bc:docs/round427-evidence/xian-cinematic.json > ../ashfall-xian-evidence/xian-cinematic.json
git show 5b286529bff09485bbf9c3f423390f42c47f54bc:docs/round428-evidence/xian-aligned-cinematic.json > ../ashfall-xian-evidence/xian-aligned-cinematic.json
git show 5b286529bff09485bbf9c3f423390f42c47f54bc:docs/round439-evidence/R439-native-xian.gif > ../ashfall-xian-evidence/R439-native-xian.gif
cd ../ashfall-xian-evidence
sha256sum -c <<'SHA256'
2a0a549d04dc25b7a4c65a62f79dfba8089ccc0048ac58eabbeb3b7526b4cd8b  xian-cinematic.json
aefd578f4db126e41ba42a527befec7a07db1fe90702a2217113c2032ea573d8  xian-aligned-cinematic.json
6ae768fbcfe5bf0702b785405aa45e68736aa0b58fbfd942e8b8b70b9d0507ca  R439-native-xian.gif
SHA256
```

Do not re-add these oversized files or weaken the storage cap. Preserve the archive branch. Existing round documentation and verification outcomes stay as recorded.
