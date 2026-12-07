# Fictional OPA parser fixture

These files represent two fictional control samples for parser testing. The
filenames and metric labels are informed by the tracker and manufacturer
documentation. Values, file layout, and identities are authored examples.
There is no confirmed Genexus or assay workflow version.

The manifest explicitly pairs each sample summary and DNA coverage file with
a run, sample, and library. Both runs intentionally reuse the same fictional
barcode. The first MAPD value is missing and the second is a reported zero.
The test follows manifest paths and checks that both records retain the
expected values. This verifies the fixture and its explicit associations.
Native export identity and automated joins still require validation.

The benchmark checks each file against its pinned SHA-256 fingerprint and
verifies the Info.csv Sample Name. This detects swapped file paths or modified
files relative to the authored manifest. The hashes do not independently
establish a file's native run or library identity.
