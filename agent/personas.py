import os
import json
import logging
import re
from typing import List, Dict, Any, Optional

logger = logging.getLogger("personas")

PERSONAS_STORAGE_PATH = os.getenv(
    "PERSONAS_STORAGE_PATH",
    os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "personas.json")
)

SYSTEM_PERSONAS: List[Dict[str, Any]] = [
    {
        "id": "aven-revenue-intelligence",
        "name": "SynXis AI Revenue & Dynamic Pricing Engine (Director of Revenue)",
        "description": "Hotel Director of Revenue and General Manager analyzing real-time SynXis dynamic pricing curves and RevPAR optimization models on an ultra-wide curved display in a luxury boutique resort suite.",
        "is_system": True,
        "demographic": "Visionary Hotel Director of Revenue (Age 32–45) in a modern luxury resort management suite",
        "activity": "Reviewing real-time AI revenue optimization models, dynamic room rate elasticity curves, and multi-channel booking velocity on an ultra-wide high-resolution display, soft natural architectural daylight streaming through floor-to-ceiling glass, glowing orange and cyan data analytics graphs reflecting subtly on polished stone desk, confident smiling leadership expression celebrating record ADR and RevPAR lift.",
        "hex_colors": ["#ED6E48", "#1E1D1D", "#F5F1E8", "#4A4A4A", "#FFFFFF"],
        "tags": {
            "Seasonality": "Year-Round",
            "Campaign": "Aven_Revenue_Intelligence_2026",
            "Demographic": "Revenue Directors & GMs",
            "Product": "SynXis AI Dynamic Pricing"
        }
    },
    {
        "id": "aven-smart-retailing-concierge",
        "name": "Smart Ancillary Retailing & Experience Upselling (Luxury Front Desk)",
        "description": "Sleek front-desk host in a luxury marble hotel lobby demonstrating bespoke room upgrades, private cabana packages, and fine-dining add-ons to arriving guests using Aven's intelligent commerce tablet interface.",
        "is_system": True,
        "demographic": "Refined hospitality host (Age 28–38) and affluent checking-in guests in a sunlit architectural hotel atrium",
        "activity": "Presenting personalized high-margin upgrade experiences (penthouse terrace suites, private wellness cabanas, curated sommelier tastings) on a sleek modern tablet running Aven's intelligent commerce retailing engine, soaring limestone lobby with warm ambient illumination, genuine welcoming smiles, guests delighted by seamless personalized offers that drive direct hotel ancillary revenue.",
        "hex_colors": ["#ED6E48", "#2D2C2C", "#F5F1E8", "#E5DAC9", "#FFFFFF"],
        "tags": {
            "Seasonality": "Summer/Fall 2026",
            "Campaign": "Aven_Ancillary_Retailing_Lift",
            "Demographic": "Front Desk & Guest Experience",
            "Product": "Aven SynXis Retailing Engine"
        }
    },
    {
        "id": "aven-global-crs-pipelines",
        "name": "Global CRS Distribution & Multi-Channel Pipeline (Hospitality Tech Lead)",
        "description": "Hospitality technology executives analyzing global booking transaction pipelines, OTA channel sync, and direct booking engine flow in a luxury hotel command lounge.",
        "is_system": True,
        "demographic": "Enterprise hospitality technology leaders and distribution architects (Age 30–50)",
        "activity": "Collaborating around a modern architectural command workstation, monitoring real-time global reservation distribution pipelines, GDS connectivity, and instantaneous multi-channel sync across thousands of room nights, floor-to-ceiling city panorama at twilight, focused innovative teamwork driving frictionless global bookings.",
        "hex_colors": ["#ED6E48", "#1D3557", "#2D2C2C", "#8C92AC", "#FFFFFF"],
        "tags": {
            "Seasonality": "Year-Round",
            "Campaign": "Aven_Global_Distribution_Power",
            "Demographic": "Hospitality Tech & Distribution",
            "Product": "SynXis Central Reservation System (CRS)"
        }
    },
    {
        "id": "aven-mobile-direct-booking",
        "name": "Frictionless Direct Booking & Instant Mobile Upsell (Luxury Guest Experience)",
        "description": "Affluent traveler in a designer oceanfront suite using their smartphone to instantly reserve exclusive stay amenities and customized upgrades via Aven's AI-enabled direct booking engine.",
        "is_system": True,
        "demographic": "Tech-savvy luxury traveler (Age 30–45) in a sunlit oceanfront hotel terrace",
        "activity": "Effortlessly booking a customized luxury suite upgrade and private sunset yacht charter on a smartphone displaying Aven's sleek direct commerce interface, golden hour sunbeams illuminating linen textures and infinity pool reflections, relaxed confident smile highlighting high-conversion direct booking without third-party commissions.",
        "hex_colors": ["#ED6E48", "#1D3557", "#5C6B52", "#F5F1E8", "#FFFFFF"],
        "tags": {
            "Seasonality": "Spring/Summer 2026",
            "Campaign": "Aven_Direct_Booking_Conversion",
            "Demographic": "High-Value Direct Bookers",
            "Product": "Aven Direct Booking Engine"
        }
    },
    {
        "id": "aven-executive-portfolio-roi",
        "name": "Enterprise Portfolio Revenue Growth & ROI (Hotel Ownership Boardroom)",
        "description": "Hotel portfolio owners and VP of Commercial Operations celebrating annual revenue growth and conversion lift delivered by Aven's AI platform.",
        "is_system": True,
        "demographic": "Hotel ownership group and VP of Commercial Operations (Age 35–55) in a panoramic boardroom",
        "activity": "Presenting annual portfolio commercial performance and profit margin expansion driven by Aven Hospitality's unified commerce platform, large architectural digital display showing double-digit direct revenue growth metrics and automated channel yield, elegant boardroom with warm ambient lighting overlooking skyline at dusk, inspiring toast to scalable hospitality growth.",
        "hex_colors": ["#ED6E48", "#2D2C2C", "#D4AF37", "#4A4A4A", "#FFFFFF"],
        "tags": {
            "Seasonality": "Year-Round",
            "Campaign": "Aven_Enterprise_ROI_Growth",
            "Demographic": "Hotel Owners & Portfolio VPs",
            "Product": "Aven Enterprise Commerce Suite"
        }
    }
]

DEFAULT_PERSONA_ID = "aven-revenue-intelligence"


class PersonaManager:
    def __init__(self, storage_path: str = PERSONAS_STORAGE_PATH):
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
        return re.sub(r"[-\s]+", "-", s) or "custom-persona"

    def load_data(self) -> Dict[str, Any]:
        """Loads personas and active default from disk, creating default state if missing."""
        if not os.path.exists(self.storage_path):
            initial_data = {
                "default_persona_id": DEFAULT_PERSONA_ID,
                "custom_personas": []
            }
            self.save_data(initial_data)
            return {
                "default_persona_id": DEFAULT_PERSONA_ID,
                "personas": list(SYSTEM_PERSONAS)
            }

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            default_id = data.get("default_persona_id", DEFAULT_PERSONA_ID)
            custom_personas = data.get("custom_personas", [])

            # Merge system personas + custom personas
            combined = list(SYSTEM_PERSONAS)
            for cp in custom_personas:
                cp["is_system"] = False
                combined.append(cp)

            # Ensure valid default_id
            all_ids = {p["id"] for p in combined}
            if default_id not in all_ids:
                default_id = DEFAULT_PERSONA_ID

            return {
                "default_persona_id": default_id,
                "personas": combined
            }
        except Exception as e:
            logger.error(f"Error reading personas storage at {self.storage_path}: {e}")
            return {
                "default_persona_id": DEFAULT_PERSONA_ID,
                "personas": list(SYSTEM_PERSONAS)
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
            logger.error(f"Error saving personas storage at {self.storage_path}: {e}")
            return False

    def get_personas_payload(self) -> Dict[str, Any]:
        """Returns the full dictionary of personas and current default."""
        return self.load_data()

    def save_persona(self, persona_dict: Dict[str, Any], overwrite_id: Optional[str] = None) -> Dict[str, Any]:
        """Saves a new custom persona or updates an existing custom persona."""
        data = self.load_data()
        custom_personas = [p for p in data["personas"] if not p.get("is_system", False)]
        default_id = data["default_persona_id"]

        name = persona_dict.get("name", "").strip() or "Untitled Persona"
        target_id = overwrite_id

        # If overwriting existing custom persona
        existing_idx = None
        if target_id:
            for idx, p in enumerate(custom_personas):
                if p["id"] == target_id:
                    existing_idx = idx
                    break

        if existing_idx is not None:
            # Update existing custom persona
            updated_persona = {
                **persona_dict,
                "id": target_id,
                "name": name,
                "is_system": False
            }
            custom_personas[existing_idx] = updated_persona
            saved_id = target_id
        else:
            # Generate new unique id
            base_id = self._slugify(name)
            candidate_id = base_id
            existing_all_ids = {p["id"] for p in SYSTEM_PERSONAS} | {p["id"] for p in custom_personas}
            counter = 1
            while candidate_id in existing_all_ids:
                candidate_id = f"{base_id}-{counter}"
                counter += 1

            new_persona = {
                **persona_dict,
                "id": candidate_id,
                "name": name,
                "is_system": False
            }
            custom_personas.append(new_persona)
            saved_id = candidate_id

        # Persist custom personas to file
        disk_data = {
            "default_persona_id": default_id,
            "custom_personas": custom_personas
        }
        self.save_data(disk_data)

        res = self.load_data()
        res["saved_persona_id"] = saved_id
        return res

    def set_default(self, persona_id: str) -> Dict[str, Any]:
        """Sets the specified persona id as active default."""
        data = self.load_data()
        all_ids = {p["id"] for p in data["personas"]}
        if persona_id not in all_ids:
            persona_id = DEFAULT_PERSONA_ID

        custom_personas = [p for p in data["personas"] if not p.get("is_system", False)]
        disk_data = {
            "default_persona_id": persona_id,
            "custom_personas": custom_personas
        }
        self.save_data(disk_data)
        return self.load_data()

    def delete_persona(self, persona_id: str) -> Dict[str, Any]:
        """Deletes a custom persona (system personas cannot be deleted)."""
        data = self.load_data()
        custom_personas = [p for p in data["personas"] if not p.get("is_system", False)]
        default_id = data["default_persona_id"]

        # Filter out persona
        updated_custom = [p for p in custom_personas if p["id"] != persona_id]

        # If deleted persona was default, fallback to system default
        if default_id == persona_id:
            default_id = DEFAULT_PERSONA_ID

        disk_data = {
            "default_persona_id": default_id,
            "custom_personas": updated_custom
        }
        self.save_data(disk_data)
        return self.load_data()


persona_manager = PersonaManager()
