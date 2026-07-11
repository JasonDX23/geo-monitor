import numpy as np
import piexif
import xarray as xr
from PIL import Image

# 1. Load the GDAS GRIB file using xarray
# Replace 'gdas.t00z.pgrb2.1p00.f000' with your actual file path
grib_file = r"E:\Codework\geo_monitor\misc\gdas.t12z.pgrb2.1p00.grib"

try:
    ds = xr.open_dataset(
        grib_file,
        engine="cfgrib",
        backend_kwargs={"filter_by_keys": {"shortName": ["u", "v"]}},
    )
except Exception as e:
    print(f"Error loading GRIB file: {e}")
    raise

# 2. Extract components (Selecting first isobaric level as a demonstration)
u_wind = ds["u"].values
v_wind = ds["v"].values

# Calculate min/max for U and V
min_u, max_u = float(np.nanmin(u_wind)), float(np.nanmax(u_wind))
min_v, max_v = float(np.nanmin(v_wind)), float(np.nanmax(v_wind))

# Calculate Speed magnitude: $Speed = \sqrt{u^2 + v^2}$
speed = np.sqrt(u_wind**2 + v_wind**2)
min_speed, max_speed = float(np.nanmin(speed)), float(np.nanmax(speed))

# 3. Normalize U and V data to 0-255 for Red and Green channels
# Handling edge case where max == min to prevent division by zero
u_norm = (
    np.zeros_like(u_wind)
    if max_u == min_u
    else (u_wind - min_u) / (max_u - min_u) * 255
)
v_norm = (
    np.zeros_like(v_wind)
    if max_v == min_v
    else (v_wind - min_v) / (max_v - min_v) * 255
)

# Handle NaNs / Mask (Blue channel acts as NoData mask if needed, here we use 255 for valid data)
mask = np.where(np.isnan(u_wind) | np.isnan(v_wind), 0, 255)
u_norm = np.nan_to_num(u_norm, nan=0).astype(np.uint8)
v_norm = np.nan_to_num(v_norm, nan=0).astype(np.uint8)
b_channel = mask.astype(np.uint8)

# Stack channels into an RGB Image (R=U, G=V, B=Mask)
# Invert y-axis if map orientation appears upside down (flipud)
rgb_array = np.dstack(
    (np.flipud(u_norm), np.flipud(v_norm), np.flipud(b_channel))
)
img = Image.fromarray(rgb_array, "RGB")

# Save temporary image without EXIF first
output_jpeg = "public/wind.jpeg"
img.save(output_jpeg, "JPEG", quality=100)

# 4. Construct the precise EXIF string required by Method 2
# Format: min-u,max-u;min-v,max-v;min-speed,max-speed;
exif_string = f"{min_u},{max_u};{min_v},{max_v};{min_speed},{max_speed};"
print(f"Generated EXIF ImageDescription: {exif_string}")

# 5. Insert into 0th IFD -> ImageDescription (Tag ID: 270)
exif_dict = {"0th": {}, "Exif": {}, "GPS": {}, "1st": {}, "thumbnail": None}
exif_dict["0th"][piexif.ImageIFD.ImageDescription] = exif_string.encode(
    "utf-8"
)

# Dump and write back to image
exif_bytes = piexif.dump(exif_dict)
piexif.insert(exif_bytes, output_jpeg)

print(f"Successfully created {output_jpeg} matching ParticleMotion specs!")