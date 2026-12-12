# Raw tool output for the demo queries

Produced by `agent/catalog_api.py` on the built catalog. Nothing here was written by a model.

## Q1. Spec lookup (customer mode)

Call: `get_product("Jetson Orin Nano 8GB", fields=["power_min_w", "power_max_w", "power_super_min_w", "power_super_max_w"])`

```json
{
 "mode": "customer",
 "product": "Jetson Orin Nano 8GB",
 "product_type": "System-on-Module",
 "manufacturer": "NVIDIA",
 "source_file": "NVIDIA_Jetson_Orin_Nano_8GB_datasheet.pdf",
 "identity_sources": {
  "product_type": {
   "page": 1,
   "source_type": "derived",
   "rule": "Copied from the Device Type row."
  },
  "manufacturer": {
   "page": 1,
   "source_type": "derived",
   "rule": "The table has no Manufacturer row. The Compute Platforms row reads 'NVIDIA Jetson', so the maker is NVIDIA."
  }
 },
 "values": [
  {
   "field": "power_min_w",
   "value": 7,
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "power_max_w",
   "value": 15,
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "power_super_min_w",
   "value": 7,
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "power_super_max_w",
   "value": 25,
   "page": 1,
   "source_type": "table"
  }
 ],
 "not_in_spec_table": [],
 "notes": [
  {
   "type": "summary_vs_table_conflict",
   "field": "power",
   "note": "The summary line says \"7–25W\". The table lists 7–15 W in base mode and 7–25 W in Super mode (p.1). The summary figure matches the Super mode row. The table values are used, each with its mode."
  }
 ],
 "summary": {
  "text": "Entry Ampere SoM; up to 67 INT8 TOPS (Super mode), 1024 CUDA + 32 Tensor cores, 6-core Cortex-A78AE, 8GB LPDDR5 (102 GB/s), 7–25W.",
  "source": "NVIDIA_Jetson_Orin_Nano_8GB_datasheet.pdf, p.1 (summary)"
 }
}
```

## Q2. Compare (customer mode)

Call: `compare_products(["Jetson AGX Orin 64GB", "Jetson AGX Orin Industrial"])`

```json
{
 "mode": "customer",
 "products": [
  {
   "product": "Jetson AGX Orin 64GB",
   "product_type": "System-on-Module",
   "manufacturer": "NVIDIA",
   "source_file": "NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf",
   "identity_sources": {
    "product_type": {
     "page": 1,
     "source_type": "derived",
     "rule": "Copied from the Device Type row."
    },
    "manufacturer": {
     "page": 1,
     "source_type": "derived",
     "rule": "The table has no Manufacturer row. The Compute Platforms row reads 'NVIDIA Jetson', so the maker is NVIDIA."
    }
   }
  },
  {
   "product": "Jetson AGX Orin Industrial",
   "product_type": "System-on-Module",
   "manufacturer": "NVIDIA",
   "source_file": "NVIDIA_Jetson_AGX_Orin_Industrial_datasheet.pdf",
   "identity_sources": {
    "product_type": {
     "page": 1,
     "source_type": "derived",
     "rule": "Copied from the Device Type row."
    },
    "manufacturer": {
     "page": 1,
     "source_type": "derived",
     "rule": "The table has no Manufacturer row. The Compute Platforms row reads 'NVIDIA Jetson', so the maker is NVIDIA."
    }
   }
  }
 ],
 "same": [
  "platform",
  "module_family",
  "device_type",
  "power_min_w",
  "memory_gb",
  "form_factor",
  "compute_platform",
  "memory_type",
  "memory_bw_gbps",
  "cpu_cores",
  "gpu_architecture",
  "gpu_cuda_cores",
  "tensor_cores",
  "nvdla_engines"
 ],
 "different": [
  "ai_perf_tops",
  "power_max_w",
  "fp32_tflops",
  "module_ttp_max_c",
  "ai_perf_basis_summary"
 ],
 "not_compared": {
  "fields": [
   "cpu_type"
  ],
  "why": "At least one product has no row for this field in its spec table. That is not a difference and it never means 'No'."
 },
 "rows": [
  {
   "field": "platform",
   "same": true,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": "Jetson",
     "page": 1,
     "source_type": "derived",
     "rule": "The Compute Platforms row without the 'NVIDIA ' prefix."
    },
    "Jetson AGX Orin Industrial": {
     "value": "Jetson",
     "page": 1,
     "source_type": "derived",
     "rule": "The Compute Platforms row without the 'NVIDIA ' prefix."
    }
   }
  },
  {
   "field": "module_family",
   "same": true,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": "Jetson AGX Orin",
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": "Jetson AGX Orin",
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "device_type",
   "same": true,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": "System-on-Module",
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": "System-on-Module",
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "ai_perf_tops",
   "unit": "TOPS",
   "same": false,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": 275,
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": 248,
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "power_min_w",
   "unit": "W",
   "same": true,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": 15,
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": 15,
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "power_max_w",
   "unit": "W",
   "same": false,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": 60,
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": 75,
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "memory_gb",
   "unit": "GB",
   "same": true,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": 64,
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": 64,
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "form_factor",
   "same": true,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": "699-pin B2B (100x87mm)",
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": "699-pin B2B (100x87mm)",
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "compute_platform",
   "same": true,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": "NVIDIA Jetson",
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": "NVIDIA Jetson",
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "fp32_tflops",
   "unit": "TFLOPS",
   "same": false,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": 5.3,
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": 4.8,
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "memory_type",
   "same": true,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": "LPDDR5",
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": "LPDDR5",
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "memory_bw_gbps",
   "unit": "GB/s",
   "same": true,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": 204.8,
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": 204.8,
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "module_ttp_max_c",
   "unit": "°C",
   "same": false,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": 80,
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": 85,
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "cpu_cores",
   "same": true,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": 12,
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": 12,
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "gpu_architecture",
   "same": true,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": "Ampere",
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": "Ampere",
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "gpu_cuda_cores",
   "same": true,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": 2048,
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": 2048,
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "tensor_cores",
   "same": true,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": 64,
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": 64,
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "nvdla_engines",
   "same": true,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": 2,
     "page": 1,
     "source_type": "table"
    },
    "Jetson AGX Orin Industrial": {
     "value": 2,
     "page": 1,
     "source_type": "table"
    }
   }
  },
  {
   "field": "ai_perf_basis_summary",
   "same": false,
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": "INT8 TOPS (sparse)",
     "page": 1,
     "source_type": "summary"
    },
    "Jetson AGX Orin Industrial": {
     "value": "INT8 TOPS",
     "page": 1,
     "source_type": "summary"
    }
   }
  },
  {
   "field": "cpu_type",
   "same": "not compared",
   "values": {
    "Jetson AGX Orin 64GB": {
     "value": "12-core Cortex-A78AE",
     "page": 1,
     "source_type": "summary"
    },
    "Jetson AGX Orin Industrial": {
     "value": null,
     "status": "not_stated"
    }
   }
  }
 ],
 "comparability": {
  "ai_perf_tops": {
   "comparable": true,
   "caveats": [
    "What each datasheet states for this figure: Jetson AGX Orin 64GB: INT8, sparse (from the summary, p.1); Jetson AGX Orin Industrial: INT8, sparsity not stated (from the summary, p.1). Some sides do not state a part of the basis. No stated part differs, so the figures are ranked as printed."
   ],
   "basis": [
    {
     "product": "Jetson AGX Orin 64GB",
     "precision": "INT8",
     "sparsity": "sparse",
     "printed": "INT8 TOPS (sparse)",
     "stated_in": "the summary",
     "source_file": "NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf",
     "page": 1,
     "source_type": "summary"
    },
    {
     "product": "Jetson AGX Orin Industrial",
     "precision": "INT8",
     "sparsity": "not stated",
     "printed": "INT8 TOPS",
     "stated_in": "the summary",
     "source_file": "NVIDIA_Jetson_AGX_Orin_Industrial_datasheet.pdf",
     "page": 1,
     "source_type": "summary"
    }
   ]
  }
 },
 "summaries": {
  "Jetson AGX Orin 64GB": {
   "text": "Flagship Ampere SoM; up to 275 INT8 TOPS (sparse), 2048 CUDA + 64 Tensor cores, 12-core Cortex-A78AE, 64GB LPDDR5 (204.8 GB/s), dual NVDLA, 15–60W.",
   "source": "NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p.1 (summary)"
  },
  "Jetson AGX Orin Industrial": {
   "text": "Industrial-grade Ampere SoM; up to 248 INT8 TOPS, 2048 CUDA + 64 Tensor cores, 64GB LPDDR5, extended temp, 15–75W; pin-compatible with AGX Orin.",
   "source": "NVIDIA_Jetson_AGX_Orin_Industrial_datasheet.pdf, p.1 (summary)"
  }
 }
}
```

## Q3. Filter, customer mode

Call: `search_products([cooling eq Fanless, op_temp_min_c lte -20, poe eq Yes, cellular eq 5G], product_type="Edge System")`

```json
{
 "mode": "customer",
 "matches": [
  {
   "product": "EAC-2100",
   "product_type": "Edge System",
   "manufacturer": "Vecow",
   "source_file": "Vecow_EAC_2100_datasheet.pdf",
   "lifecycle_status": "Active",
   "identity_sources": {
    "product_type": {
     "page": 1,
     "source_type": "derived",
     "rule": "The table has no Device Type row and has a Manufacturer row, so the product is a partner edge system."
    },
    "manufacturer": {
     "page": 1,
     "source_type": "table"
    },
    "lifecycle_status": {
     "page": 1,
     "source_type": "table"
    }
   },
   "checks": [
    {
     "field": "cooling",
     "value": "Fanless",
     "page": 1,
     "source_type": "table",
     "needed": "eq Fanless",
     "result": "pass"
    },
    {
     "field": "op_temp_min_c",
     "value": -20,
     "page": 1,
     "source_type": "table",
     "needed": "lte -20",
     "result": "pass"
    },
    {
     "field": "poe",
     "value": "Yes",
     "page": 1,
     "source_type": "table",
     "needed": "eq True",
     "result": "pass"
    },
    {
     "field": "cellular",
     "value": "5G",
     "page": 2,
     "source_type": "table",
     "needed": "eq 5G",
     "result": "pass"
    }
   ],
   "conditions": [
    {
     "field": "op_temp_condition",
     "value": "Depends on power mode",
     "page": 1,
     "source_type": "table",
     "note": "Always show this condition next to the operating temperature."
    }
   ],
   "match_type": "match"
  }
 ],
 "matches_total": 1,
 "partial_matches": [
  {
   "product": "AIB-MN33-S1",
   "product_type": "Edge System",
   "manufacturer": "Aetina",
   "source_file": "Aetina_AIB_MN33_S1_datasheet.pdf",
   "lifecycle_status": "Active",
   "identity_sources": {
    "product_type": {
     "page": 1,
     "source_type": "derived",
     "rule": "The table has no Device Type row and has a Manufacturer row, so the product is a partner edge system."
    },
    "manufacturer": {
     "page": 1,
     "source_type": "table"
    },
    "lifecycle_status": {
     "page": 1,
     "source_type": "table"
    }
   },
   "checks": [
    {
     "field": "op_temp_min_c",
     "value": -25,
     "page": 1,
     "source_type": "table",
     "needed": "lte -20",
     "result": "pass"
    },
    {
     "field": "poe",
     "value": "Yes",
     "page": 1,
     "source_type": "table",
     "needed": "eq True",
     "result": "pass"
    },
    {
     "field": "cellular",
     "value": "5G",
     "page": 2,
     "source_type": "table",
     "needed": "eq 5G",
     "result": "pass"
    }
   ],
   "conditions": [
    {
     "field": "op_temp_condition",
     "value": "Depends on power mode",
     "page": 1,
     "source_type": "table",
     "note": "Always show this condition next to the operating temperature."
    }
   ],
   "not_in_spec_table": [
    {
     "field": "cooling",
     "value": null,
     "in_spec_table": false,
     "status": "not_stated",
     "detail": "Not in the spec table. Not mentioned in the summary. Never read this as 'No'.",
     "needed": "eq Fanless"
    }
   ],
   "recommend": false,
   "why_partial": "A required field is not in the spec table. Say so and offer to confirm."
  }
 ],
 "partial_matches_more": 0,
 "excluded": [
  {
   "product": "Blox - MX1010-1",
   "product_type": "Edge System",
   "source_file": "AI_Blox_Blox_MX1010_1_datasheet.pdf",
   "reasons": [
    "cellular is 4G/LTE (needed eq 5G)"
   ],
   "failed_checks": [
    {
     "field": "cellular",
     "value": "4G/LTE",
     "page": 1,
     "source_type": "table",
     "needed": "eq 5G",
     "result": "fail"
    }
   ]
  }
 ],
 "excluded_more": 0,
 "end_of_life_not_shown": {
  "count": 1,
  "say": "1 end-of-life product not shown.",
  "counts": "end-of-life products that would have been among the rows shown"
 },
 "summaries": {
  "AIB-MN33-S1": {
   "text": "Aetina Mini Series palm-sized carrier board + Jetson Orin NX 8GB (Super Mode) platform, 117 TOPS, 1x GbE + 2x GbE PoE PSE (802.3af, 30W total), 2x 4-lane MIPI CSI-2, HDMI 2.0, 3x USB Type-A + OTG Type-C, CAN FD, RS-232/422/485, 7x GPIO, M.2 B/E/M-key with 128GB NVMe, 12-24 VDC, -25 to +80 °C.",
   "source": "Aetina_AIB_MN33_S1_datasheet.pdf, p.1 (summary)"
  }
 }
}
```

## Q3. Filter, Sales mode

Call: `same call, RF_MODE=sales`

```json
{
 "mode": "sales",
 "matches": [
  {
   "product": "EAC-2100",
   "product_type": "Edge System",
   "manufacturer": "Vecow",
   "source_file": "Vecow_EAC_2100_datasheet.pdf",
   "lifecycle_status": "Active",
   "identity_sources": {
    "product_type": {
     "page": 1,
     "source_type": "derived",
     "rule": "The table has no Device Type row and has a Manufacturer row, so the product is a partner edge system."
    },
    "manufacturer": {
     "page": 1,
     "source_type": "table"
    },
    "lifecycle_status": {
     "page": 1,
     "source_type": "table"
    }
   },
   "checks": [
    {
     "field": "cooling",
     "value": "Fanless",
     "page": 1,
     "source_type": "table",
     "needed": "eq Fanless",
     "result": "pass"
    },
    {
     "field": "op_temp_min_c",
     "value": -20,
     "page": 1,
     "source_type": "table",
     "needed": "lte -20",
     "result": "pass"
    },
    {
     "field": "poe",
     "value": "Yes",
     "page": 1,
     "source_type": "table",
     "needed": "eq True",
     "result": "pass"
    },
    {
     "field": "cellular",
     "value": "5G",
     "page": 2,
     "source_type": "table",
     "needed": "eq 5G",
     "result": "pass"
    }
   ],
   "conditions": [
    {
     "field": "op_temp_condition",
     "value": "Depends on power mode",
     "page": 1,
     "source_type": "table",
     "note": "Always show this condition next to the operating temperature."
    }
   ],
   "notes": [
    {
     "type": "variant_not_in_catalog",
     "field": "memory",
     "note": "The table lists 8 GB of memory (p.1) and the module family 'Jetson Xavier NX'. The catalog's Jetson Xavier NX module has a different memory size (Jetson Xavier NX 16GB: 16 GB). The product uses a variant that has no datasheet in this catalog."
    }
   ],
   "match_type": "match"
  },
  {
   "product": "reComputer Industrial J2012",
   "product_type": "Edge System",
   "manufacturer": "Seeed Studio",
   "source_file": "Seeed_Studio_reComputer_Industrial_J2012_datasheet.pdf",
   "lifecycle_status": "EOL (end of life)",
   "identity_sources": {
    "product_type": {
     "page": 1,
     "source_type": "derived",
     "rule": "The table has no Device Type row and has a Manufacturer row, so the product is a partner edge system."
    },
    "manufacturer": {
     "page": 1,
     "source_type": "table"
    },
    "lifecycle_status": {
     "page": 2,
     "source_type": "table"
    }
   },
   "match_type": "conditional match",
   "condition_note": "Fanless, requires airflow (datasheet)",
   "checks": [
    {
     "field": "cooling",
     "value": "Fanless",
     "page": 1,
     "source_type": "table",
     "needed": "eq Fanless",
     "result": "pass"
    },
    {
     "field": "op_temp_min_c",
     "value": -20,
     "page": 1,
     "source_type": "table",
     "needed": "lte -20",
     "result": "pass"
    },
    {
     "field": "poe",
     "value": "Yes",
     "page": 1,
     "source_type": "table",
     "needed": "eq True",
     "result": "pass"
    },
    {
     "field": "cellular",
     "value": "5G",
     "page": 2,
     "source_type": "table",
     "needed": "eq 5G",
     "result": "pass"
    }
   ],
   "conditions": [
    {
     "field": "op_temp_condition",
     "value": "Requires airflow",
     "page": 1,
     "source_type": "table",
     "note": "Always show this condition next to the operating temperature."
    }
   ],
   "notes": [
    {
     "type": "lifecycle_eol",
     "field": "lifecycle_status",
     "note": "The table lists Lifecycle Status: EOL (p.2)."
    }
   ]
  }
 ],
 "matches_total": 2,
 "partial_matches": [
  {
   "product": "AIB-MN33-S1",
   "product_type": "Edge System",
   "manufacturer": "Aetina",
   "source_file": "Aetina_AIB_MN33_S1_datasheet.pdf",
   "lifecycle_status": "Active",
   "identity_sources": {
    "product_type": {
     "page": 1,
     "source_type": "derived",
     "rule": "The table has no Device Type row and has a Manufacturer row, so the product is a partner edge system."
    },
    "manufacturer": {
     "page": 1,
     "source_type": "table"
    },
    "lifecycle_status": {
     "page": 1,
     "source_type": "table"
    }
   },
   "checks": [
    {
     "field": "op_temp_min_c",
     "value": -25,
     "page": 1,
     "source_type": "table",
     "needed": "lte -20",
     "result": "pass"
    },
    {
     "field": "poe",
     "value": "Yes",
     "page": 1,
     "source_type": "table",
     "needed": "eq True",
     "result": "pass"
    },
    {
     "field": "cellular",
     "value": "5G",
     "page": 2,
     "source_type": "table",
     "needed": "eq 5G",
     "result": "pass"
    }
   ],
   "conditions": [
    {
     "field": "op_temp_condition",
     "value": "Depends on power mode",
     "page": 1,
     "source_type": "table",
     "note": "Always show this condition next to the operating temperature."
    }
   ],
   "notes": [
    {
     "type": "variant_not_in_catalog",
     "field": "compute_module",
     "note": "The table names the module 'Jetson Orin NX 8GB' (p.2). That variant has no datasheet in this catalog. Same-family module in the catalog: Jetson Orin NX 16GB. Its specs are not this product's specs."
    }
   ],
   "not_in_spec_table": [
    {
     "field": "cooling",
     "value": null,
     "in_spec_table": false,
     "status": "not_stated",
     "detail": "Not in the spec table. Not mentioned in the summary. Never read this as 'No'.",
     "needed": "eq Fanless"
    }
   ],
   "recommend": false,
   "why_partial": "A required field is not in the spec table. Say so and offer to confirm."
  }
 ],
 "partial_matches_more": 0,
 "excluded": [
  {
   "product": "Blox - MX1010-1",
   "product_type": "Edge System",
   "source_file": "AI_Blox_Blox_MX1010_1_datasheet.pdf",
   "reasons": [
    "cellular is 4G/LTE (needed eq 5G)"
   ],
   "failed_checks": [
    {
     "field": "cellular",
     "value": "4G/LTE",
     "page": 1,
     "source_type": "table",
     "needed": "eq 5G",
     "result": "fail"
    }
   ]
  },
  {
   "product": "NRU-120S",
   "product_type": "Edge System",
   "source_file": "Neousys_NRU_120S_datasheet.pdf",
   "reasons": [
    "cooling is Fan/Fanless (needed eq Fanless)",
    "cellular is 4G/LTE (needed eq 5G)"
   ],
   "failed_checks": [
    {
     "field": "cooling",
     "value": "Fan/Fanless",
     "page": 1,
     "source_type": "table",
     "needed": "eq Fanless",
     "result": "fail"
    },
    {
     "field": "cellular",
     "value": "4G/LTE",
     "page": 2,
     "source_type": "table",
     "needed": "eq 5G",
     "result": "fail"
    }
   ],
   "lifecycle_status": "EOL (end of life)"
  }
 ],
 "excluded_more": 0,
 "summaries": {
  "AIB-MN33-S1": {
   "text": "Aetina Mini Series palm-sized carrier board + Jetson Orin NX 8GB (Super Mode) platform, 117 TOPS, 1x GbE + 2x GbE PoE PSE (802.3af, 30W total), 2x 4-lane MIPI CSI-2, HDMI 2.0, 3x USB Type-A + OTG Type-C, CAN FD, RS-232/422/485, 7x GPIO, M.2 B/E/M-key with 128GB NVMe, 12-24 VDC, -25 to +80 °C.",
   "source": "Aetina_AIB_MN33_S1_datasheet.pdf, p.1 (summary)"
  }
 }
}
```

## Q4. Recommend (customer mode)

Call: `search_products([power_max_w lte 75], sort_by="ai_perf_tops", limit=4)`

```json
{
 "mode": "customer",
 "matches": [
  {
   "product": "Jetson T4000",
   "product_type": "System-on-Module",
   "manufacturer": "NVIDIA",
   "source_file": "NVIDIA_Jetson_T4000_datasheet.pdf",
   "identity_sources": {
    "product_type": {
     "page": 1,
     "source_type": "derived",
     "rule": "Copied from the Device Type row."
    },
    "manufacturer": {
     "page": 1,
     "source_type": "derived",
     "rule": "The table has no Manufacturer row. The Compute Platforms row reads 'NVIDIA Jetson', so the maker is NVIDIA."
    }
   },
   "checks": [
    {
     "field": "power_max_w",
     "value": 70,
     "page": 1,
     "source_type": "table",
     "needed": "lte 75",
     "result": "pass"
    },
    {
     "field": "ai_perf_tops",
     "value": 600,
     "page": 1,
     "source_type": "table",
     "result": "sort field"
    }
   ],
   "notes": [
    {
     "type": "vendor_claim_check",
     "field": "fp4",
     "note": "The summary line says \"over 4x AGX Orin AI compute\". The table lists 600 TOPS for Jetson T4000 (p.1). The Jetson AGX Orin tables list 200 TOPS for Jetson AGX Orin 32GB; 275 TOPS for Jetson AGX Orin 64GB; 248 TOPS for Jetson AGX Orin Industrial. On the same unit that is 2.2x to 3.0x. The table also lists an FP4 figure of 1,200 TFLOPS for Jetson T4000. FP4 TFLOPS and TOPS are different units, so the headline figure and the TOPS rows are not on the same unit."
    }
   ],
   "match_type": "match"
  },
  {
   "product": "Jetson AGX Orin 64GB",
   "product_type": "System-on-Module",
   "manufacturer": "NVIDIA",
   "source_file": "NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf",
   "identity_sources": {
    "product_type": {
     "page": 1,
     "source_type": "derived",
     "rule": "Copied from the Device Type row."
    },
    "manufacturer": {
     "page": 1,
     "source_type": "derived",
     "rule": "The table has no Manufacturer row. The Compute Platforms row reads 'NVIDIA Jetson', so the maker is NVIDIA."
    }
   },
   "checks": [
    {
     "field": "power_max_w",
     "value": 60,
     "page": 1,
     "source_type": "table",
     "needed": "lte 75",
     "result": "pass"
    },
    {
     "field": "ai_perf_tops",
     "value": 275,
     "page": 1,
     "source_type": "table",
     "result": "sort field"
    }
   ],
   "match_type": "match"
  },
  {
   "product": "Jetson AGX Orin Industrial",
   "product_type": "System-on-Module",
   "manufacturer": "NVIDIA",
   "source_file": "NVIDIA_Jetson_AGX_Orin_Industrial_datasheet.pdf",
   "identity_sources": {
    "product_type": {
     "page": 1,
     "source_type": "derived",
     "rule": "Copied from the Device Type row."
    },
    "manufacturer": {
     "page": 1,
     "source_type": "derived",
     "rule": "The table has no Manufacturer row. The Compute Platforms row reads 'NVIDIA Jetson', so the maker is NVIDIA."
    }
   },
   "checks": [
    {
     "field": "power_max_w",
     "value": 75,
     "page": 1,
     "source_type": "table",
     "needed": "lte 75",
     "result": "pass"
    },
    {
     "field": "ai_perf_tops",
     "value": 248,
     "page": 1,
     "source_type": "table",
     "result": "sort field"
    }
   ],
   "match_type": "match"
  },
  {
   "product": "Jetson AGX Orin 32GB",
   "product_type": "System-on-Module",
   "manufacturer": "NVIDIA",
   "source_file": "NVIDIA_Jetson_AGX_Orin_32GB_datasheet.pdf",
   "identity_sources": {
    "product_type": {
     "page": 1,
     "source_type": "derived",
     "rule": "Copied from the Device Type row."
    },
    "manufacturer": {
     "page": 1,
     "source_type": "derived",
     "rule": "The table has no Manufacturer row. The Compute Platforms row reads 'NVIDIA Jetson', so the maker is NVIDIA."
    }
   },
   "checks": [
    {
     "field": "power_max_w",
     "value": 40,
     "page": 1,
     "source_type": "table",
     "needed": "lte 75",
     "result": "pass",
     "super_mode": {
      "field": "power_super_max_w",
      "value": 60,
      "page": 1,
      "source_type": "table",
      "meets_requirement": true
     }
    },
    {
     "field": "ai_perf_tops",
     "value": 200,
     "page": 1,
     "source_type": "table",
     "result": "sort field"
    }
   ],
   "match_type": "match"
  }
 ],
 "matches_total": 10,
 "partial_matches": [
  {
   "product": "IGX Orin 700",
   "product_type": "Board Kit",
   "manufacturer": "NVIDIA",
   "source_file": "NVIDIA_IGX_Orin_700_datasheet.pdf",
   "identity_sources": {
    "product_type": {
     "page": 1,
     "source_type": "derived",
     "rule": "Copied from the Device Type row."
    },
    "manufacturer": {
     "page": 1,
     "source_type": "derived",
     "rule": "The table has no Manufacturer row. The Compute Platforms row reads 'NVIDIA IGX', so the maker is NVIDIA."
    }
   },
   "checks": [
    {
     "field": "ai_perf_tops",
     "value": 1705,
     "page": 1,
     "source_type": "table",
     "result": "sort field"
    }
   ],
   "not_in_spec_table": [
    {
     "field": "power_max_w",
     "value": null,
     "in_spec_table": false,
     "status": "not_in_spec_table",
     "detail": "Not in the spec table. These summary clauses were matched by keyword. Read them, then quote them as the vendor's summary line, not as a table value.",
     "summary_mentions": [
      {
       "text": "up to 125 W without dGPU",
       "page": 1,
       "source_type": "summary"
      }
     ],
     "needed": "lte 75"
    }
   ],
   "recommend": false,
   "why_partial": "A required field is not in the spec table. Say so and offer to confirm."
  },
  {
   "product": "AIB-MN33-S1",
   "product_type": "Edge System",
   "manufacturer": "Aetina",
   "source_file": "Aetina_AIB_MN33_S1_datasheet.pdf",
   "lifecycle_status": "Active",
   "identity_sources": {
    "product_type": {
     "page": 1,
     "source_type": "derived",
     "rule": "The table has no Device Type row and has a Manufacturer row, so the product is a partner edge system."
    },
    "manufacturer": {
     "page": 1,
     "source_type": "table"
    },
    "lifecycle_status": {
     "page": 1,
     "source_type": "table"
    }
   },
   "checks": [
    {
     "field": "ai_perf_tops",
     "value": 70,
     "page": 2,
     "source_type": "table",
     "result": "sort field"
    }
   ],
   "notes": [
    {
     "type": "summary_vs_table_conflict",
     "field": "ai_perf",
     "note": "The summary line says \"117 TOPS\". The table lists 70 TOPS in base mode and 117 TOPS in Super mode (p.2). The summary figure matches the Super mode row. The table values are used, each with its mode."
    }
   ],
   "not_in_spec_table": [
    {
     "field": "power_max_w",
     "value": null,
     "in_spec_table": false,
     "related_table_value": {
      "field": "max_power_consumption_w",
      "value": 78,
      "page": 1,
      "source_type": "table",
      "note": "A different attribute: the whole system's Max Power Consumption, not a module Power Envelope. Shown for context, not tested."
     },
     "status": "not_stated",
     "detail": "Not in the spec table. Not mentioned in the summary. Never read this as 'No'.",
     "needed": "lte 75"
    }
   ],
   "recommend": false,
   "why_partial": "A required field is not in the spec table. Say so and offer to confirm."
  },
  {
   "product": "EAC-2100",
   "product_type": "Edge System",
   "manufacturer": "Vecow",
   "source_file": "Vecow_EAC_2100_datasheet.pdf",
   "lifecycle_status": "Active",
   "identity_sources": {
    "product_type": {
     "page": 1,
     "source_type": "derived",
     "rule": "The table has no Device Type row and has a Manufacturer row, so the product is a partner edge system."
    },
    "manufacturer": {
     "page": 1,
     "source_type": "table"
    },
    "lifecycle_status": {
     "page": 1,
     "source_type": "table"
    }
   },
   "checks": [
    {
     "field": "ai_perf_tops",
     "value": 21,
     "page": 2,
     "source_type": "table",
     "result": "sort field"
    }
   ],
   "not_in_spec_table": [
    {
     "field": "power_max_w",
     "value": null,
     "in_spec_table": false,
     "status": "not_stated",
     "detail": "Not in the spec table. Not mentioned in the summary. Never read this as 'No'.",
     "needed": "lte 75"
    }
   ],
   "recommend": false,
   "why_partial": "A required field is not in the spec table. Say so and offer to confirm."
  }
 ],
 "partial_matches_more": 1,
 "excluded": [
  {
   "product": "IGX T5000",
   "product_type": "System-on-Module",
   "source_file": "NVIDIA_IGX_T5000_datasheet.pdf",
   "reasons": [
    "power_max_w is 130 (needed lte 75)"
   ],
   "failed_checks": [
    {
     "field": "power_max_w",
     "value": 130,
     "page": 1,
     "source_type": "table",
     "needed": "lte 75",
     "result": "fail"
    }
   ]
  },
  {
   "product": "IGX Thor Developer Kit Mini",
   "product_type": "Developer Kit",
   "source_file": "NVIDIA_IGX_Thor_Developer_Kit_Mini_datasheet.pdf",
   "reasons": [
    "power_max_w is 130 (needed lte 75)"
   ],
   "failed_checks": [
    {
     "field": "power_max_w",
     "value": 130,
     "page": 1,
     "source_type": "table",
     "needed": "lte 75",
     "result": "fail"
    }
   ]
  },
  {
   "product": "Jetson AGX Thor T5000",
   "product_type": "System-on-Module",
   "source_file": "NVIDIA_Jetson_AGX_Thor_T5000_datasheet.pdf",
   "reasons": [
    "power_max_w is 130 (needed lte 75)"
   ],
   "failed_checks": [
    {
     "field": "power_max_w",
     "value": 130,
     "page": 1,
     "source_type": "table",
     "needed": "lte 75",
     "result": "fail"
    }
   ]
  }
 ],
 "excluded_more": 0,
 "ranking": {
  "sort_by": "ai_perf_tops",
  "comparable": true,
  "caveats": [
   "What each datasheet states for this figure: Jetson T4000: basis not stated; Jetson AGX Orin 64GB: INT8, sparse (from the summary, p.1); Jetson AGX Orin Industrial: INT8, sparsity not stated (from the summary, p.1); Jetson AGX Orin 32GB: INT8, sparse (from the table, p.1). Some sides do not state a part of the basis. No stated part differs, so the figures are ranked as printed."
  ],
  "sort_order": "highest first",
  "basis": [
   {
    "product": "Jetson T4000",
    "precision": "not stated",
    "sparsity": "not stated"
   },
   {
    "product": "Jetson AGX Orin 64GB",
    "precision": "INT8",
    "sparsity": "sparse",
    "printed": "INT8 TOPS (sparse)",
    "stated_in": "the summary",
    "source_file": "NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf",
    "page": 1,
    "source_type": "summary"
   },
   {
    "product": "Jetson AGX Orin Industrial",
    "precision": "INT8",
    "sparsity": "not stated",
    "printed": "INT8 TOPS",
    "stated_in": "the summary",
    "source_file": "NVIDIA_Jetson_AGX_Orin_Industrial_datasheet.pdf",
    "page": 1,
    "source_type": "summary"
   },
   {
    "product": "Jetson AGX Orin 32GB",
    "precision": "INT8",
    "sparsity": "sparse",
    "printed": "INT8 TOPS (sparse, Base)",
    "stated_in": "the table",
    "source_file": "NVIDIA_Jetson_AGX_Orin_32GB_datasheet.pdf",
    "page": 1,
    "source_type": "table"
   }
  ],
  "order": [
   "Jetson T4000",
   "Jetson AGX Orin 64GB",
   "Jetson AGX Orin Industrial",
   "Jetson AGX Orin 32GB"
  ],
  "covers": "the 4 matches shown, out of 10"
 },
 "end_of_life_not_shown": {
  "count": 1,
  "say": "1 end-of-life product not shown.",
  "counts": "end-of-life products that would have been among the rows shown"
 },
 "summaries": {
  "AIB-MN33-S1": {
   "text": "Aetina Mini Series palm-sized carrier board + Jetson Orin NX 8GB (Super Mode) platform, 117 TOPS, 1x GbE + 2x GbE PoE PSE (802.3af, 30W total), 2x 4-lane MIPI CSI-2, HDMI 2.0, 3x USB Type-A + OTG Type-C, CAN FD, RS-232/422/485, 7x GPIO, M.2 B/E/M-key with 128GB NVMe, 12-24 VDC, -25 to +80 °C.",
   "source": "Aetina_AIB_MN33_S1_datasheet.pdf, p.1 (summary)"
  },
  "EAC-2100": {
   "text": "Vecow EAC-2100 fanless edge AI system on Jetson Xavier NX (21 TOPS); 4 GMSL2 Fakra-Z, 4 GigE LAN w/ 2 PoE+, CAN, 9-50V.",
   "source": "Vecow_EAC_2100_datasheet.pdf, p.1 (summary)"
  },
  "IGX Orin 700": {
   "text": "IGX Orin MicroATX board kit with dGPU support, functional safety, integrated dual 100Gb/s ConnectX-7 and BMC; up to 1705 TOPS, 64GB LPDDR5 with ECC, up to 125 W without dGPU, 10-year lifecycle (until 2033).",
   "source": "NVIDIA_IGX_Orin_700_datasheet.pdf, p.1 (summary)"
  }
 }
}
```

## Q5a. Not in the catalog: price (customer mode)

Call: `get_product("Jetson AGX Orin 64GB", fields=["price_usd_list"])`

```json
{
 "mode": "customer",
 "product": "Jetson AGX Orin 64GB",
 "product_type": "System-on-Module",
 "manufacturer": "NVIDIA",
 "source_file": "NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf",
 "identity_sources": {
  "product_type": {
   "page": 1,
   "source_type": "derived",
   "rule": "Copied from the Device Type row."
  },
  "manufacturer": {
   "page": 1,
   "source_type": "derived",
   "rule": "The table has no Manufacturer row. The Compute Platforms row reads 'NVIDIA Jetson', so the maker is NVIDIA."
  }
 },
 "values": [],
 "not_in_spec_table": [
  {
   "field": "price_usd_list",
   "value": null,
   "in_spec_table": false,
   "status": "not_stated",
   "detail": "Not in the spec table. Not mentioned in the summary. Never read this as 'No'."
  }
 ],
 "summary": {
  "text": "Flagship Ampere SoM; up to 275 INT8 TOPS (sparse), 2048 CUDA + 64 Tensor cores, 12-core Cortex-A78AE, 64GB LPDDR5 (204.8 GB/s), dual NVDLA, 15–60W.",
  "source": "NVIDIA_Jetson_AGX_Orin_64GB_datasheet.pdf, p.1 (summary)"
 }
}
```

## Q5b. Hand-off (customer mode)

Call: `request_followup(question=..., requirements={product, quantity}, reason="pricing_availability")`

```json
{
 "logged": true,
 "reason": "pricing_availability",
 "suggested_owner": "Sales",
 "what_happened": "One line was added to the local file followups.jsonl. Nothing was sent.",
 "say": "I have logged this for Sales to follow up."
}
```

## Pocket A. EOL product asked by name (customer mode)

Call: `get_product("Jetson TX2")`

```json
{
 "mode": "customer",
 "product": "Jetson TX2",
 "product_type": "System-on-Module",
 "manufacturer": "NVIDIA",
 "source_file": "NVIDIA_Jetson_TX2_datasheet.pdf",
 "lifecycle_status": "EOL (end of life)",
 "identity_sources": {
  "product_type": {
   "page": 1,
   "source_type": "derived",
   "rule": "Copied from the Device Type row."
  },
  "manufacturer": {
   "page": 1,
   "source_type": "derived",
   "rule": "The table has no Manufacturer row. The Compute Platforms row reads 'NVIDIA Jetson', so the maker is NVIDIA."
  },
  "lifecycle_status": {
   "page": 1,
   "source_type": "table"
  }
 },
 "end_of_life": {
  "lifecycle_label": "End of life",
  "page": 1,
  "source_type": "table",
  "note": "This product is end of life. It is shown because it was asked for by name. No datasheet states a migration path, so do not name an official substitute. Current products may be listed only with the label 'spec-similar, not an official migration path'.",
  "handoff_logged": {
   "logged": true,
   "reason": "replacement_wanted",
   "suggested_owner": "Sales",
   "what_happened": "One line was added to the local file followups.jsonl. Nothing was sent.",
   "say": "I have logged this for Sales to follow up."
  }
 },
 "values": [
  {
   "field": "product_type",
   "value": "System-on-Module",
   "page": 1,
   "source_type": "derived",
   "rule": "Copied from the Device Type row."
  },
  {
   "field": "manufacturer",
   "value": "NVIDIA",
   "page": 1,
   "source_type": "derived",
   "rule": "The table has no Manufacturer row. The Compute Platforms row reads 'NVIDIA Jetson', so the maker is NVIDIA."
  },
  {
   "field": "platform",
   "value": "Jetson",
   "page": 1,
   "source_type": "derived",
   "rule": "The Compute Platforms row without the 'NVIDIA ' prefix."
  },
  {
   "field": "module_family",
   "value": "Jetson TX2",
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "lifecycle_status",
   "value": "EOL",
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "device_type",
   "value": "System-on-Module",
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "power_min_w",
   "value": 7.5,
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "power_max_w",
   "value": 15,
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "memory_gb",
   "value": 8,
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "form_factor",
   "value": "400-pin B2B (50x87mm)",
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "compute_platform",
   "value": "NVIDIA Jetson",
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "fp32_tflops",
   "value": 0.666,
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "memory_type",
   "value": "LPDDR4",
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "memory_bw_gbps",
   "value": 59.7,
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "module_ttp_max_c",
   "value": 80,
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "cpu_cores",
   "value": 6,
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "gpu_architecture",
   "value": "Pascal",
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "gpu_cuda_cores",
   "value": 256,
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "tensor_cores",
   "value": 0,
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "nvdla_engines",
   "value": 0,
   "page": 1,
   "source_type": "table"
  },
  {
   "field": "cpu_type",
   "value": "dual-Denver + 4-core Cortex-A57",
   "page": 1,
   "source_type": "summary"
  }
 ],
 "not_in_spec_table": [
  {
   "field": "ai_perf_tops",
   "value": null,
   "in_spec_table": false,
   "status": "not_stated",
   "detail": "Not in the spec table. Not mentioned in the summary. Never read this as 'No'."
  },
  {
   "field": "ai_perf_basis",
   "value": null,
   "in_spec_table": false,
   "status": "not_stated",
   "detail": "Not in the spec table. Not mentioned in the summary. Never read this as 'No'."
  },
  {
   "field": "fp4_tflops",
   "value": null,
   "in_spec_table": false,
   "status": "not_stated",
   "detail": "Not in the spec table. Not mentioned in the summary. Never read this as 'No'."
  }
 ],
 "summary": {
  "text": "Pascal SoM; 1.33 TFLOPS FP16, 256 CUDA cores, dual-Denver + 4-core Cortex-A57, 8GB LPDDR4, 7.5–15W.",
  "source": "NVIDIA_Jetson_TX2_datasheet.pdf, p.1 (summary)"
 }
}
```

## Pocket B1. Wi-Fi on EAC-2100 (customer mode)

Call: `get_product("EAC-2100", fields=["wifi_bluetooth"])`

```json
{
 "mode": "customer",
 "product": "EAC-2100",
 "product_type": "Edge System",
 "manufacturer": "Vecow",
 "source_file": "Vecow_EAC_2100_datasheet.pdf",
 "lifecycle_status": "Active",
 "identity_sources": {
  "product_type": {
   "page": 1,
   "source_type": "derived",
   "rule": "The table has no Device Type row and has a Manufacturer row, so the product is a partner edge system."
  },
  "manufacturer": {
   "page": 1,
   "source_type": "table"
  },
  "lifecycle_status": {
   "page": 1,
   "source_type": "table"
  }
 },
 "values": [],
 "not_in_spec_table": [
  {
   "field": "wifi_bluetooth",
   "value": null,
   "in_spec_table": false,
   "status": "not_stated",
   "detail": "Not in the spec table. Not mentioned in the summary. Never read this as 'No'."
  }
 ],
 "summary": {
  "text": "Vecow EAC-2100 fanless edge AI system on Jetson Xavier NX (21 TOPS); 4 GMSL2 Fakra-Z, 4 GigE LAN w/ 2 PoE+, CAN, 9-50V.",
  "source": "Vecow_EAC_2100_datasheet.pdf, p.1 (summary)"
 }
}
```

## Pocket B2. Wi-Fi on IGX Thor Developer Kit Mini (customer mode)

Call: `get_product("IGX Thor Developer Kit Mini", fields=["wifi_bluetooth"])`

```json
{
 "mode": "customer",
 "product": "IGX Thor Developer Kit Mini",
 "product_type": "Developer Kit",
 "manufacturer": "NVIDIA",
 "source_file": "NVIDIA_IGX_Thor_Developer_Kit_Mini_datasheet.pdf",
 "identity_sources": {
  "product_type": {
   "page": 1,
   "source_type": "derived",
   "rule": "Copied from the Device Type row."
  },
  "manufacturer": {
   "page": 1,
   "source_type": "derived",
   "rule": "The table has no Manufacturer row. The Compute Platforms row reads 'NVIDIA IGX', so the maker is NVIDIA."
  }
 },
 "values": [],
 "not_in_spec_table": [
  {
   "field": "wifi_bluetooth",
   "value": null,
   "in_spec_table": false,
   "status": "not_in_spec_table",
   "detail": "Not in the spec table. These summary clauses were matched by keyword. Read them, then quote them as the vendor's summary line, not as a table value.",
   "summary_mentions": [
    {
     "text": "Wi-Fi 6E",
     "page": 1,
     "source_type": "summary"
    }
   ]
  }
 ],
 "summary": {
  "text": "Compact IGX Thor development kit for robotic safety built on the IGX T5000 module; 2070 FP4 TFLOPS (sparse), 128GB LPDDR5X, QSFP28 4x25GbE, 5GbE RJ45, Wi-Fi 6E, safety MCU, 40-130 W. Size 243.19 x 112.40 x 56.88 mm (height includes feet, carrier board, module and thermal solution).",
  "source": "NVIDIA_IGX_Thor_Developer_Kit_Mini_datasheet.pdf, p.1 (summary)"
 }
}
```

## Follow-up log after these runs (`followups.jsonl`)

```json
{"timestamp": "2026-12-12T10:15:07+00:00", "mode": "customer", "question": "Price and lead time for 1,000 Jetson AGX Orin 64GB modules", "requirements": {"product": "Jetson AGX Orin 64GB", "quantity": 1000}, "reason": "pricing_availability", "suggested_owner": "Sales", "contact": null}
{"timestamp": "2026-12-12T10:15:07+00:00", "mode": "customer", "question": "Customer asked about Jetson TX2 (EOL).", "requirements": {"product": "Jetson TX2"}, "reason": "replacement_wanted", "suggested_owner": "Sales", "contact": null}
```
