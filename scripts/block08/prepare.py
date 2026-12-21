"""Build the teaching extract from the official ICOS Hartheim FLUXMET_HH archive."""
from pathlib import Path
from zipfile import ZipFile
import pandas as pd

root = Path(__file__).resolve().parent
archive = next(root.parent.glob("*DE-Har*FLUXMET_HH*.zip"))
names = {"TA_F": "temperature", "VPD_F": "vpd", "SW_IN_F": "radiation",
         "SWC_F_MDS_1": "soil_water", "P_F": "rain", "GPP_NT_VUT_REF": "gpp",
         "NEE_VUT_REF": "nee", "H_F_MDS": "shf", "LE_F_MDS": "le"}
qc = {"H_F_MDS_QC": "shf_qc", "P_F_QC": "rain_qc", "TA_F_QC": "temperature_qc", "VPD_F_QC": "vpd_qc", "SW_IN_F_QC": "radiation_qc",
      "SWC_F_MDS_1_QC": "soil_water_qc", "NEE_VUT_REF_QC": "nee_qc", "LE_F_MDS_QC": "le_qc"}
columns = ["TIMESTAMP_START", "TIMESTAMP_END", *names, *qc]
with ZipFile(archive) as z:
    member = next(n for n in z.namelist() if "_FLUXMET_HH_" in n)
    with z.open(member) as f:
        chunks = []
        for rows in pd.read_csv(f, usecols=columns, na_values=-9999, chunksize=12000):
            rows = rows[rows.TIMESTAMP_START.between(202001010000, 202512312330)]
            if not rows.empty:
                chunks.append(rows)
data = pd.concat(chunks).rename(columns={**names, **qc})
data.index = pd.to_datetime(data.pop("TIMESTAMP_START").astype(str), format="%Y%m%d%H%M")
end = pd.to_datetime(data.pop("TIMESTAMP_END").astype(str), format="%Y%m%d%H%M")
assert (end.to_numpy() - data.index == pd.Timedelta(minutes=30)).all()
assert data.index.equals(pd.date_range(data.index.min(), data.index.max(), freq="30min"))
data["et"] = data.pop("le") * 1800 / 2450000  # mm per 30-minute interval
data.to_csv(root / "half_hourly.csv.gz", index_label="time")
print(member, len(data))
print(data.loc["2025-07-06":"2025-07-10"].describe().round(2).to_string())


