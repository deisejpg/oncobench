# Fictional OPA observations pilot

Three questions exercise source attribution across two fictional runs that
reuse a barcode. They cover missing MAPD versus zero, exact comparison of
end-to-end coverage, and DNA versus RNA read counts. Answers use source paths
relative to the fixture root and one-based source lines. The key is evaluator
input and is excluded from model prompts.

The inline condition receives both normalized records. The MCP condition
uses exact sample IDs to retrieve the same records through local stdio.
Neither condition uses clinical thresholds. The manifest supplies explicit
file associations for authored fixtures. Native Genexus export compatibility
and automated file matching require separate validation.

The verified live comparison scored 3/3 in both conditions. See the [results](RESULTS.md) and the [runbook](../../../RUNBOOK.md) for running and scoring this pilot.
