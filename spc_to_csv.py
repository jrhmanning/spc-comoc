import argparse
import json
import sys
from datetime import datetime
from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
import spc


def load_operator_profiles() -> dict[str, dict[str, Optional[str]]]:
    profiles_path = Path(__file__).with_name("operators.json")
    with profiles_path.open(encoding="utf-8") as profiles_file:
        profiles = json.load(profiles_file)

    if not isinstance(profiles, dict):
        raise ValueError(f"{profiles_path} must contain a JSON object")

    for alias, profile in profiles.items():
        if (
            not isinstance(alias, str)
            or not isinstance(profile, dict)
            or not isinstance(profile.get("operator"), str)
            or "orcid" not in profile
            or (
                profile["orcid"] is not None
                and not isinstance(profile["orcid"], str)
            )
        ):
            raise ValueError(
                f"Invalid operator profile for {alias!r} in {profiles_path}; "
                "each profile needs a string 'operator' and a string or null 'orcid'"
            )

    return profiles


def save_operator_profiles(
    profiles: dict[str, dict[str, Optional[str]]],
) -> None:
    profiles_path = Path(__file__).with_name("operators.json")
    with profiles_path.open("w", encoding="utf-8") as profiles_file:
        json.dump(profiles, profiles_file, indent=4, ensure_ascii=False)
        profiles_file.write("\n")


def resolve_operator_profile(
    alias: str,
    profiles: dict[str, dict[str, Optional[str]]],
    parser: argparse.ArgumentParser,
) -> dict[str, Optional[str]]:
    if alias in profiles:
        return profiles[alias]

    if not sys.stdin.isatty():
        parser.error(
            f"Unknown author {alias!r}; author details can only be added "
            "from an interactive terminal"
        )

    print(f"No profile found for {alias!r}. Add a new operator profile.")
    operator = input("Operator full name: ").strip()
    if not operator:
        parser.error("Operator full name cannot be empty")

    orcid = input("ORCID ID (press Enter if none): ").strip() or None
    profile = {"operator": operator, "orcid": orcid}
    profiles[alias] = profile
    save_operator_profiles(profiles)
    print(f"Saved operator profile {alias!r} to operators.json")
    return profile


def convert_spc(
    input_path: Path,
    output_path: Path,
    author: dict[str, Optional[str]],
) -> None:
    f = spc.File(str(input_path))

    log = {
        key.decode("ascii"): value.decode("ascii").strip()
        for key, value in f.log_dict.items()
    }

    saturated_text = log["Sample_is_Saturated"].casefold()
    if saturated_text not in {"true", "false"}:
        raise ValueError(f"Unexpected saturation value: {saturated_text!r}")

    meta = {
        "File_name": input_path.stem,
        "Operator": author["operator"],
        "Operator ORCID": author["orcid"],
        "Acquisition date and time": datetime.strptime(
            log["Acquisition_Date_and_Time"], "%m/%d/%Y %H:%M:%S"
        ).isoformat(timespec="seconds"),
        "Detector temperature (C)": float(log["Detector_Temperature_C"]),
        "date report generated": datetime.now().isoformat(timespec="seconds"),
        "Sample state": "liquid",
        "sample quantity": 2.0,
        "sample quantity unit": "ml",
        "comment": log["Comment"],
        "experiment type": "Raman spectrum",
        "spectrometer model": log["Spectrometer_Model"],
        "spectrometer serial number": log["Spectrometer_Serial_Number"],
        "SDK version": log["SDK_Version"],
        "laser wavelength": float(log["Channel_1_Laser_Wavelength"]),
        "grating part number": log["Grating_Part_Number"],
        "x-axis label": str(f.xlabel),
        "y-axis label": str(f.ylabel),
        "z-axis label": str(f.zlabel),
        "instrument initial wavelength (nm)": float(
            log["Channel_1_Low_Lambda_First_Point"]
        ),
        "instrument final wavelength (nm)": float(
            log["Channel_1_Low_Lambda_Last_Point"]
        ),
        "number of datapoints": int(log["Channel_1_Low_Lambda_NumPoints"]),
        "datapoint wavelength interval nm": float(
            log["Resampling_Interval_Wavelength_nm"]
        ),
        "datapoint wavenumber interval cm-1": float(
            log["Resampling_Interval_Wavenumber_rs"]
        ),
        "exposure length ms": float(log["Exposure_Length_ms"]),
        "detector saturated": saturated_text == "true",
        "no.contained spectra": int(f.fnsub),
    }

    x = np.asarray(f.x, dtype=float)
    spectra_data = {"x": x}

    for i, subfile in enumerate(f.sub, start=1):
        y = np.asarray(subfile.y, dtype=float)
        if x.shape != y.shape:
            raise ValueError(
                f"Subfile {i}: x and y shapes differ ({x.shape} vs {y.shape})"
            )
        spectra_data[f"y{i}"] = y

    spectra = pd.DataFrame(spectra_data)
    width = len(spectra.columns)

    # Metadata key/value pairs occupy the first two columns; remaining cells are NaN.
    metadata_rows = pd.DataFrame(list(meta.items())).reindex(
        columns=range(width)
    )
    separator = pd.DataFrame([[np.nan] * width], columns=range(width))

    spectra.columns = range(width)
    output = pd.concat(
        [metadata_rows, separator, spectra],
        ignore_index=True,
    )
    output.columns = ["x"] + [
        f"y{i}" for i in range(1, len(f.sub) + 1)
    ]

    output.to_csv(output_path, index=False, na_rep="NaN")
    print(f"Wrote {output_path} ({len(output)} rows, {width} columns)")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert SPC files to metadata-plus-spectra CSV files."
    )
    parser.add_argument(
        "input",
        type=Path,
        help="An .spc file or a directory containing .spc files",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help=(
            "For a file input, the output .csv path; "
            "for a directory input, the output directory"
        ),
    )
    parser.add_argument(
        "-a",
        "--author",
        type=str.lower,
        default="default",
        help="Author profile identifier from operators.json (default: default)",
    )
    args = parser.parse_args()

    operator_profiles = load_operator_profiles()
    author = resolve_operator_profile(args.author, operator_profiles, parser)

    input_path = args.input.expanduser()

    if not input_path.exists():
        parser.error(f"Input does not exist: {input_path}")

    if input_path.is_file():
        if input_path.suffix.casefold() != ".spc":
            parser.error(f"Input file must have an .spc extension: {input_path}")

        output_path = args.output or input_path.with_suffix(".csv")
        if output_path.suffix.casefold() != ".csv":
            parser.error("For a single file, --output must be a .csv file path")

        output_path.parent.mkdir(parents=True, exist_ok=True)
        convert_spc(input_path, output_path, author)
        return

    if not input_path.is_dir():
        parser.error(f"Input must be an .spc file or a directory: {input_path}")

    spc_files = sorted(
        path
        for path in input_path.iterdir()
        if path.is_file() and path.suffix.casefold() == ".spc"
    )
    if not spc_files:
        parser.error(f"No .spc files found in: {input_path}")

    output_dir = args.output or input_path / "converted_csv"
    if output_dir.exists() and not output_dir.is_dir():
        parser.error(f"For a directory input, --output must be a directory: {output_dir}")

    output_dir.mkdir(parents=True, exist_ok=True)

    for spc_path in spc_files:
        output_path = output_dir / f"{spc_path.stem}.csv"
        convert_spc(spc_path, output_path, author)


if __name__ == "__main__":
    main()