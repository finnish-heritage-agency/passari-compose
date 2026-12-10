# Mock MuseumPlus

Local stand-in for MuseumPlus, so Passari can run in `docker compose` without
a real MuseumPlus or PAS connection.

```bash
cd passari-compose
docker compose -f docker-compose.dev.yml up -d --build
docker compose -f docker-compose.dev.yml exec worker bash

# inside the worker
sync-objects && sync-attachments && sync-hashes   # fills the DB from the mock
download-object 1234567 && create-sip 1234567     # run the pipeline directly
```

Test objects are described in `data/module/README.md` (e.g. 1234567 packages
fine; 1234577 has a TIFF that fails SIP creation).

## Adding an object

Add files under `data/` (no restart needed):

| File                                  | Content                                                   |
|---------------------------------------|-----------------------------------------------------------|
| `module/Object/<id>.xml`              | Object XML; reference attachments with `ObjMultimediaRef` |
| `module/Object/<id>/export/45005.xml` | LIDO report                                               |
| `module/Multimedia/<mid>.xml`         | Multimedia XML (`MulOriginalFileTxt` = filename)          |
| `module/Multimedia/<mid>/attachment`  | The attachment file itself                                |

The `moduleItem id` attribute is the object/attachment ID used everywhere.
