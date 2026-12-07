# Learning from `AIF` files for reporting Raman spectra metadata


| Tag | Example from AIF | Description | Raman equivalent | Note |
|---|---|---|---|---|
| `material` | `300E baseline` | Sample name | As AIF | Parsed |
| `operator` | `JRHM` | Operator identifier | As AIF | Manual |
| `date` | `2018-03-10T16:04:55` | Acquisition date | As AIF | Parsed |
| `adsorbate` | `N2` | Adsorbate gas | None | N/A |
| `date_finished` | `2018-04-10T12:00:18` | date at end of acquisition | As AIF | Parsed, irrelevant? |
| `temperature` | `77.3` | Measurement temperature | As AIF |Parsed, detector temperature? |
| `temperature_unit` | `K` | measurement temperature unit | As AIF | As above |
| `date_report` | `2018-01-11T15:08:10` | Data export date | As AIF | Parsed |
| `material_mass` | `0.0598` | Sample quantity | As AIF | Manual |
| `material_mass_unit` | `g` | Sample quantity unit | As AIF | Manual |
| `comment` | `P1` | User comment during measurement | As AIF | Parsed |
| `pressure_mode` | `absolute` | X axis type | As AIF?  | Parsed |
| `pressure_unit` | `kPa` | X axis unit | As AIF | Parsed |
| `original_pressure_string` | `kPa` | Y axis parsing artefact | As AIF | Parsed, unnecessary |
| `loading_basis` | `molar` | Y axis basis | As AIF | Parsed |
| `loading_unit` | `cm3(STP)` | Y axis unit | As AIF | Parsed, inferred? |
| `material_basis` | `mass` | Normalisation factor for fitting | Measurement duration | Parsed |
| `material_unit` | `g` | Normalisation factor unit | Measurement time unit | Parsed |
| `original_loading_string` | `cm³/g STP` | Y axis parsing artefact | As AIF | Parsed, unnecessary |
| `apparatus` | `MicroActive 4.06` | Instrument model | As AIF | Parsed? |
| `apparatus_details` | `Serial # 1805  Unit 1  Port 1` | Instrument serial number | As AIF | Parsed? |

#### Potential other fields to consider: 
* Laser wavelength
* Laser power
* Detector model
* Detector serial no.
* No. points
* X-axis increment

#### Schema headings to steal from headers.txt:
**N.B. *italicised* names are not explicitly held within the file.**
1. *File name* (implicit) <xsd:string>
2. *Operator* (manually entered) <xsd:string>
3. Acquisition_Date_and_Time  <xsd:dateTime>
4. *Ambient temperature* (Manually entered? default 20) <xsd:float>
5. *Temperature unit* (Manually entered, default Celsius) <xsd:string>
6. *date reported* (implicit - code as *today*) <xsd:dateTime>
7. *Sample state* (manually entered - solid/liquid) <xsd:string in xsd:enumeration ="solid", xsd:enumeration ="liquid">
8. *Sample quantity* (Manually entered, optional?) <xsd:float>
9. *Quantity unit* (manually enterred, infer mg or mL from *7*) <xsd:string>
10. Comment <xsd:string>
11. Experiment type <xsd:string>
12. Spectrometer_Model <xsd:string>
13. Spectrometer_Serial_Number <xsd:string>
14. SDK_Version <xsd:string>
15. Channel_1_Laser_Wavelength <xsd:float> *N.B. I need to specify somewhere this is nm, right>*
16. Grating_Part_Number <xsd:string>
17. X axis type (split type from unit) <xsd:string>
18. X axis type (split unit from type) <xsd:string>
19. Z axis type <xsd:string>
20. Channel_1_Low_Lambda_Last_Point <xsd:float>
21. Channel_1_Low_Lambda_First_Point <xsd:float>
22. Channel_1_Low_Lambda_NumPoints <xsd:integer>
23. Resampling_Interval_Wavenumber_rs <xsd:float>
24. Resampling_Interval_Wavelength_nm <xsd:float>
25. Exposure_Length_ms <xsd:float> *N.B. or int?*
26. Sample_is_Saturated <xsd:boolean>
27. Subfile count <xsd:integer>
28. SubFile_Number <xsd:integer>
