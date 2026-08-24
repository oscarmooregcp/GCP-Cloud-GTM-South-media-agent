import os
import json
import logging
import re
from typing import List, Dict, Any, Optional

logger = logging.getLogger("palettes")

PALETTES_STORAGE_PATH = os.getenv(
    "PALETTES_STORAGE_PATH",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "palettes.json")
)

SYSTEM_PALETTES: List[Dict[str, Any]] = [
    {
        "id": "aven-signature-terracotta",
        "name": "Aven Signature Terracotta & Alabaster",
        "description": "Flagship Brand: Aven Terracotta (#ED6E48), Dark Anthracite (#2D2C2C), Warm Alabaster (#F5F1E8), Warm Sand (#E5DAC9), Pure White (#FFFFFF)",
        "is_system": True,
        "hex_colors": ["#ED6E48", "#2D2C2C", "#F5F1E8", "#E5DAC9", "#FFFFFF"],
        "guideline_notes": "Aven Hospitality flagship brand palette. 60% Dark Anthracite (#2D2C2C) and Warm Alabaster (#F5F1E8) architectural baseline, 30% Warm Sand (#E5DAC9) organic tone, 10% Aven Terracotta (#ED6E48) focal punch. Angular tech-minimalism meets warm-spectrum hospitality intelligence.",
        "guidelines_file_name": "Aven_Hospitality_Brand_Standards.pdf",
        "reference_image": ""
    },
    {
        "id": "aven-warm-intelligence",
        "name": "Warm-Spectrum Intelligence",
        "description": "Modern Hotelier: Terracotta (#ED6E48), Deep Espresso (#1E1D1D), Warm Linen (#FAF7F2), Slate Graphite (#4A4A4A), Soft Bone (#F5F1E8)",
        "is_system": True,
        "hex_colors": ["#ED6E48", "#1E1D1D", "#FAF7F2", "#4A4A4A", "#F5F1E8"],
        "guideline_notes": "Warm-spectrum intelligence for digital hotel operations, modern concierge tablets, and streamlined check-in interfaces. High tonal contrast with rich natural wood and soft linen backdrops.",
        "guidelines_file_name": "Aven_Commerce_Intelligence.txt",
        "reference_image": ""
    },
    {
        "id": "aven-resort-luxury",
        "name": "Elevated Resort & Coastal Horizon",
        "description": "Luxury Destination: Coastal Indigo (#1D3557), Terracotta Sunset (#ED6E48), Olive Bronze (#5C6B52), Sunlit Linen (#F5F1E8), Crisp White (#FFFFFF)",
        "is_system": True,
        "hex_colors": ["#1D3557", "#ED6E48", "#5C6B52", "#F5F1E8", "#FFFFFF"],
        "guideline_notes": "High-end resort vacation experiences, oceanfront private cabanas, and sunset yacht excursions. Golden-hour directional lighting with lush coastal botanicals and deep ocean tones.",
        "guidelines_file_name": "Aven_Resort_Retailing_Guide.pdf",
        "reference_image": ""
    },
    {
        "id": "aven-gastronomy-cellar",
        "name": "Sommelier & Culinary Twilight",
        "description": "Fine Dining & Wine: Vintage Burgundy (#6B1D2F), Warm Cognac (#A85D3B), Dark Anthracite (#2D2C2C), Champagne Gold (#D4AF37), Alabaster (#F5F1E8)",
        "is_system": True,
        "hex_colors": ["#6B1D2F", "#A85D3B", "#2D2C2C", "#D4AF37", "#F5F1E8"],
        "guideline_notes": "Bespoke culinary tastings, sommelier wine pairings, and atmospheric private dining rooms. Warm tungsten candlelight, crystal specular reflections, and artisanal plated gastronomy.",
        "guidelines_file_name": "Aven_Gastronomy_Standards.txt",
        "reference_image": ""
    },
    {
        "id": "aven-angular-minimalism",
        "name": "Precision-Driven Minimalist Slate",
        "description": "Sleek Tech & Architecture: Dark Charcoal (#2D2C2C), Steel Slate (#475569), Silver Mist (#94A3B8), Warm Alabaster (#F5F1E8), Terracotta (#ED6E48)",
        "is_system": True,
        "hex_colors": ["#2D2C2C", "#475569", "#94A3B8", "#F5F1E8", "#ED6E48"],
        "guideline_notes": "Architectural precision and modern hospitality tech. Clean lines, floor-to-ceiling glass, geometric dynamism, and sophisticated natural lighting.",
        "guidelines_file_name": "Aven_Tech_Architecture.txt",
        "reference_image": ""
    }
]

DEFAULT_PALETTE_ID = "aven-signature-terracotta"


class PaletteManager:
    def __init__(self, storage_path: str = PALETTES_STORAGE_PATH):
        self.storage_path = storage_path
        self._ensure_storage_directory()

    def _ensure_storage_directory(self):
        dir_path = os.path.dirname(self.storage_path)
        if dir_path and not os.path.exists(dir_path):
            try:
                os.makedirs(dir_path, exist_ok=True)
            except Exception as e:
                logger.warning(f"Could not create storage directory {dir_path}: {e}")

    def _slugify(self, text: str) -> str:
        s = re.sub(r"[^\w\s-]", "", text).strip().lower()
        return re.sub(r"[-\s]+", "-", s) or "custom-palette"

    def load_data(self) -> Dict[str, Any]:
        """Loads palettes and active default from disk, creating default state if missing."""
        if not os.path.exists(self.storage_path):
            initial_data = {
                "default_palette_id": DEFAULT_PALETTE_ID,
                "custom_palettes": []
            }
            self.save_data(initial_data)
            return {
                "default_palette_id": DEFAULT_PALETTE_ID,
                "palettes": list(SYSTEM_PALETTES)
            }

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            default_id = data.get("default_palette_id", DEFAULT_PALETTE_ID)
            custom_palettes = data.get("custom_palettes", [])

            # Merge system palettes + custom palettes
            combined = list(SYSTEM_PALETTES)
            for cp in custom_palettes:
                cp["is_system"] = False
                combined.append(cp)

            # Ensure valid default_id
            all_ids = {p["id"] for p in combined}
            if default_id not in all_ids:
                default_id = DEFAULT_PALETTE_ID

            return {
                "default_palette_id": default_id,
                "palettes": combined
            }
        except Exception as e:
            logger.error(f"Error reading palettes storage at {self.storage_path}: {e}")
            return {
                "default_palette_id": DEFAULT_PALETTE_ID,
                "palettes": list(SYSTEM_PALETTES)
            }

    def save_data(self, data: Dict[str, Any]) -> bool:
        """Writes data to storage file atomically."""
        try:
            self._ensure_storage_directory()
            temp_path = f"{self.storage_path}.tmp"
            with open(temp_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            os.replace(temp_path, self.storage_path)
            return True
        except Exception as e:
            logger.error(f"Error saving palettes storage at {self.storage_path}: {e}")
            return False

    def get_palettes_payload(self) -> Dict[str, Any]:
        """Returns the full dictionary of palettes and current default."""
        return self.load_data()

    def save_palette(self, palette_dict: Dict[str, Any], overwrite_id: Optional[str] = None) -> Dict[str, Any]:
        """Saves a new custom palette/guideline or updates an existing custom palette."""
        data = self.load_data()
        custom_palettes = [p for p in data["palettes"] if not p.get("is_system", False)]
        default_id = data["default_palette_id"]

        name = palette_dict.get("name", "").strip() or "Untitled Brand Guideline"
        target_id = overwrite_id

        # Normalize hex_colors
        raw_colors = palette_dict.get("hex_colors", [])
        clean_colors = []
        for c in raw_colors:
            c_str = str(c).strip().upper()
            if not c_str.startswith("#"):
                c_str = f"#{c_str}"
            if re.match(r"^#[0-9A-F]{6}$", c_str):
                clean_colors.append(c_str)
        
        while len(clean_colors) < 5:
            clean_colors.append("#231F20")
        clean_colors = clean_colors[:5]

        # If overwriting existing custom palette
        existing_idx = None
        if target_id:
            for idx, p in enumerate(custom_palettes):
                if p["id"] == target_id:
                    existing_idx = idx
                    break

        if existing_idx is not None:
            # Update existing custom palette
            updated_palette = {
                **palette_dict,
                "id": target_id,
                "name": name,
                "hex_colors": clean_colors,
                "is_system": False
            }
            custom_palettes[existing_idx] = updated_palette
            saved_id = target_id
        else:
            # Generate new unique id
            base_id = self._slugify(name)
            candidate_id = base_id
            existing_all_ids = {p["id"] for p in SYSTEM_PALETTES} | {p["id"] for p in custom_palettes}
            counter = 1
            while candidate_id in existing_all_ids:
                candidate_id = f"{base_id}-{counter}"
                counter += 1

            new_palette = {
                **palette_dict,
                "id": candidate_id,
                "name": name,
                "hex_colors": clean_colors,
                "is_system": False
            }
            custom_palettes.append(new_palette)
            saved_id = candidate_id

        disk_data = {
            "default_palette_id": default_id,
            "custom_palettes": custom_palettes
        }
        self.save_data(disk_data)

        res = self.load_data()
        res["saved_palette_id"] = saved_id
        return res

    def set_default(self, palette_id: str) -> Dict[str, Any]:
        """Sets the specified palette id as active default."""
        data = self.load_data()
        all_ids = {p["id"] for p in data["palettes"]}
        if palette_id not in all_ids:
            palette_id = DEFAULT_PALETTE_ID

        custom_palettes = [p for p in data["palettes"] if not p.get("is_system", False)]
        disk_data = {
            "default_palette_id": palette_id,
            "custom_palettes": custom_palettes
        }
        self.save_data(disk_data)
        return self.load_data()

    def delete_palette(self, palette_id: str) -> Dict[str, Any]:
        """Deletes a custom palette (system palettes cannot be deleted)."""
        data = self.load_data()
        custom_palettes = [p for p in data["palettes"] if not p.get("is_system", False)]
        default_id = data["default_palette_id"]

        updated_custom = [p for p in custom_palettes if p["id"] != palette_id]

        if default_id == palette_id:
            default_id = DEFAULT_PALETTE_ID

        disk_data = {
            "default_palette_id": default_id,
            "custom_palettes": updated_custom
        }
        self.save_data(disk_data)
        return self.load_data()

    def parse_guidelines_text(self, text: str, filename: str = "") -> Dict[str, Any]:
        """Extracts hex codes, style rules, and suggested name from uploaded guideline text/markdown."""
        # Find all 6-character hex color codes
        hex_matches = re.findall(r"#(?:[0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b", text)
        clean_hexes = []
        for h in hex_matches:
            h_upper = h.upper()
            if len(h_upper) == 4:
                # Expand #RGB to #RRGGBB
                h_upper = f"#{h_upper[1]*2}{h_upper[2]*2}{h_upper[3]*2}"
            if h_upper not in clean_hexes:
                clean_hexes.append(h_upper)

        # If no hex found, provide standard fallback
        if not clean_hexes:
            clean_hexes = ["#F47B20", "#07AEC7", "#FFC019", "#00353E", "#231F20"]
        while len(clean_hexes) < 5:
            clean_hexes.append("#231F20")
        clean_hexes = clean_hexes[:5]

        # Extract title or filename as suggested name
        suggested_name = ""
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        for line in lines[:5]:
            if line.startswith("#"):
                suggested_name = re.sub(r"^#+\s*", "", line).strip()
                break
        
        if not suggested_name:
            if filename:
                suggested_name = os.path.splitext(filename)[0].replace("_", " ").replace("-", " ").title()
            else:
                suggested_name = "Uploaded Brand Guideline"

        # Summary of notes
        snippet = " ".join(lines[:6])
        if len(snippet) > 200:
            snippet = snippet[:197] + "..."

        return {
            "name": suggested_name,
            "description": f"Imported from {filename or 'guidelines text'}: {', '.join(clean_hexes)}",
            "hex_colors": clean_hexes,
            "guideline_notes": text[:1500] if len(text) > 1500 else text,
            "guidelines_file_name": filename or "uploaded_guidelines.txt"
        }


palette_manager = PaletteManager()
