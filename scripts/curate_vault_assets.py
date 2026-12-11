#!/usr/bin/env python3
"""Copy and optimize verified non-past-paper diagrams, maps, and photos from the Obsidian vault."""

import os
import shutil
import subprocess
from pathlib import Path

VAULT = Path("/Users/maktakwaidavidschool/Library/Mobile Documents/iCloud~md~obsidian/Documents/MakGeography")
REPO = Path("/Users/maktakwaidavidschool/.gemini/antigravity/brain/d830f643-3fb6-4f39-93cc-b04dc4aa4245/scratch/hkdse-geo-cp1-7-revision")
ASSETS = REPO / "notes" / "assets"

CURATED_MAP = {
    "cp1": [
        ("DSE Geography/Tectonic plates and movement.png", "tectonic-plates-movement.png"),
        ("Map_plate_tectonics_world.png", "world-plate-tectonics-map.png"),
        ("cutaway-earth.jpg", "earth-structure-cutaway.jpg"),
        ("Annotated_Continental_Crust_Continental_Crust_CollisionKey_TermsContinental_collisionCrustal_folding_FoldingCompression_forceCrustal_uplift_UpliftSedimentary_layersAnticline_upward_fold_Syncline_downward_fold_Mountain_peak_SummitSnow_c_image_1.png", "convergent-cc-collision.png"),
        ("Annotated_Diagram_Oceanic_Oceanic_Collision_Ocean_Trench_Subduction_zone_Oceanic_plate_Continental_plate_Trench_axis_Deepest_point_Oceanic_lithosphere_Convergent_boundary_Steep_gradient_V_shaped_trough_Volcanic_Island_Arc_Subductio_image_1.png", "convergent-oo-collision.png"),
        ("Annotated_diagramOceanic_Crust_Oceanic_Crust_Divergence_Seafloor_spreading_Forms_Mid_Oceanic_Ridge_Example_Mid_Atlantic_Ridge_East_Pacific_Rise_New_oceanic_crust_createdKey_Terms_Seafloor_spreading_Divergent_boundary_Mid_ocean_ridge__image_1.png", "divergent-oo-ridge.png"),
        ("Annotated_diagram_1_Continental_Crust_Continental_Crust_DivergenceKey_Terms_Tensional_force_Tension_Normal_faulting_Fault_line_Graben_downdropped_block_Horst_uplifted_block_Central_block_sinks_Parallel_faults_Valley_floor_Esca_image_1.png", "divergent-cc-rift.png"),
        ("transform-shear-zone-10x.jpg", "transform-shear-zone.jpg"),
        ("Intraplate_Volcanism_Hot_Spot_Mantle_PlumeHawaiian_Islands_FormationProcessMantle_plume_hot_rock_rises_from_deep_mantleVolcano_forms_on_oceanic_crustPlate_moves_volcano_moves_away_from_hot_spotVolcano_becomes_extinct_new_volcano_formsChai_image_1.png", "hotspot-mantle-plume.png"),
        ("ChaitenCrossSection.jpg", "convergent-oc-chaiten.jpg"),
        ("Create_an_educational_diagram_showing_intrusive_and_extrusive_volcanic_features_in_cross_section_Include_ALL_these_elements_with_labelsEXTRUSIVE_FEATURES_Lava_flow_on_surface_Volcanic_cone_mountain_shape_volcanic_vent_Crater_bowl_shap_image_1.png", "intrusive-extrusive-volcanism.png"),
        ("Create_an_educational_diagram_comparing_VENT_ERUPTION_and_FISSURE_ERUPTION_side_by_side_LEFT_SIDE_VENT_ERUPTION_Single_central_volcanic_ventpipe_Volcanic_cone_shape_Show_magma_rising_through_central_pipe_Explosive_or_effusive_eruption__image_1.png", "vent-vs-fissure-eruption.png"),
        ("Create_an_educational_diagram_showing_THREE_TYPES_OF_VOLCANOES_in_cross_section_side_by_side_for_comparisonLEFT_SHIELD_VOLCANO_Broad_gentle_slopes_less_than_10_degrees_Wide_base_flattened_dome_shape_Fluid_basaltic_lava_flowing_smoothl_image_1.png", "three-volcano-types.png"),
        ("Create_an_educational_diagram_showing_VOLCANIC_PRODUCTS_AND_THEIR_IMPACTS_BY_DISTANCE_from_the_crater_Include_this_layoutCENTER_OF_DIAGRAM_Show_a_cross_section_of_a_volcano_with_explosive_eruption_Ash_cloud_rising_high_Lava_flows_down_the_image_1.png", "volcanic-products-impacts.png"),
        ("Create_an_educational_cross_section_diagram_showing_EARTHQUAKE_FORMATION_AND_KEY_TERMS_Include_this_layoutCROSS_SECTION_VIEW_Show_underground_with_rock_layers_Show_a_FAULT_LINE_crack_in_crust_Show_PLATES_on_both_sides_of_the_faultKEY_EL_image_1.png", "earthquake-formation.png"),
        ("Create_an_educational_diagram_showing_EARTHQUAKE_EARLY_WARNING_SYSTEMS_Show_how_warning_worksMAIN_DIAGRAM_Timeline_showing_P_waves_and_S_waves_Draw_a_timeline_from_left_earthquake_starts_to_right_Show_Focus_underground_P_wave_circle_image_1.png", "earthquake-early-warning.png"),
        ("Create_an_educational_diagram_showing_EARTHQUAKE_ENGINEERING_SOLUTIONS_Show_4_different_technologies_in_cross_section1_BASE_ISOLATION_Show_building_with_flexible_bearingsrubber_pads_at_base_Arrows_showing_how_building_can_move_side_to_side_image_1.png", "earthquake-engineering.png"),
        ("Create_an_educational_diagram_showing_EARTHQUAKE_PLANNING_LAND_USE_MEASURES_Show_4_different_measures1_SEISMIC_ZONING_Show_map_with_different_coloured_zones_red_high_risk_yellow_medium_green_low_Show_buildings_only_in_greenyellow__image_1.png", "earthquake-landuse-planning.png"),
        ("Create_an_educational_diagram_showing_THREE_WAYS_TSUNAMIS_ARE_FORMED_Show_three_sectionsSECTION_1_SUBMARINE_EARTHQUAKE_Cross_section_Show_underwater_earthquake_occurring_Show_seafloor_moving_VERTICALLY_up_or_down_Show_water_being_push_image_1.png", "tsunami-formation.png"),
        ("Create_an_educational_diagram_showing_STRUCTURAL_MEASURES_TO_REDUCE_TSUNAMI_IMPACTS_Show_5_different_measures1_SEA_WALLS_Draw_coastline_with_concrete_wall_built_along_shore_Show_tsunami_wave_hitting_wall_and_being_blocked_Label_sea_wall_w_image_1.png", "tsunami-structural-measures.png"),
        ("Kochi-tsunami-hazard-map-2048x1448.jpg", "kochi-tsunami-hazard-map.jpg"),
        ("DSE Geography/CP1/Fig 1 Tectonic setting Panama earthquake 2026.png", "panama-earthquake-2026-map.png"),
    ],
    "cp2": [
        ("DSE Geography/CP2/CP2 MC/Coastal MC P1 - headland bay and arch (Durdle Door).jpg", "photo-durdle-door-arch.jpg"),
        ("DSE Geography/CP2/CP2 MC/Coastal MC P2 - stack and wave-cut platform (Flamborough Head).jpg", "photo-flamborough-stack.jpg"),
        ("DSE Geography/CP2/CP2 MC/Coastal MC P3 - hooked spit (Cape Cod).jpg", "photo-cape-cod-spit.jpg"),
        ("DSE Geography/CP2/CP2 MC/Coastal MC P4 - groyne (Ffrith Beach).jpg", "photo-ffrith-groyne.jpg"),
        ("DSE Geography/CP2/CP2 DBQ/Source - Wu Chau tombolo aerial photo (Wpcpey, CC BY 4.0).jpg", "photo-wu-chau-tombolo.jpg"),
        ("DSE Geography/CP2/CP2 DBQ/Source - mangrove mudflat at breakwater (Underwaterbuffalo, CC BY-SA 4.0).jpg", "photo-hk-mangrove-mudflat.jpg"),
        ("DSE Geography/CP2/CP2 DBQ/Source - Shap Sze Heung construction aerial Dec 2020 (Wpcpey, CC BY 4.0).jpg", "photo-shap-sze-heung-2020.jpg"),
        ("DSE Geography/CP2/CP2 DBQ/Source - Shap Sze Heung construction aerial May 2024 (十四鄉).jpg", "photo-shap-sze-heung-2024.jpg"),
        ("DSE Geography/CP2/CP2 DBQ/DBQ Fig1 - Deep Bay study area map.png", "map-deep-bay-study-area.png"),
        ("DSE Geography/CP2/CP2 DBQ/DBQ Fig3 - satellite images 1993 vs 2026.png", "map-deep-bay-landsat-1993-2026.png"),
        ("DSE Geography/CP2/CP2 DBQ/DBQ Fig1 - Lion Rock Kai Tak catchment contour map.png", "map-kai-tak-catchment.png"),
        ("DSE Geography/CP2/CP2 DBQ/DBQ Fig2 - storm hydrograph schematic.png", "diagram-storm-hydrograph.png"),
        ("DSE Geography/CP2/CP2 DBQ/DBQ Fig1 - Three Fathoms Cove map.png", "map-three-fathoms-cove.png"),
        ("DSE Geography/CP2/CP2 DBQ/DBQ Fig2 - tombolo formation.png", "diagram-tombolo-formation.png"),
        ("DSE Geography/CP2/CP2 DBQ/DBQ Fig2 - shore cross-section.png", "diagram-shore-cross-section.png"),
    ],
    "cp3": [
        ("DSE Geography/China iron and steel centres - map.png", "map-china-steel-centres.png"),
        ("DSE Geography/CP3/China - steel plant locations by period.png", "map-china-steel-by-period.png"),
        ("DSE Geography/CP3/Fig 1 China crude steel production 2021-2025.png", "chart-china-crude-steel.png"),
        ("DSE Geography/CP3/CP3 DBQ/Figure 1a Fangchenggang city and port.png", "map-fangchenggang-port.png"),
        ("DSE Geography/CP3/CP3 DBQ/Figure 1b Fangchenggang regional location.png", "map-fangchenggang-regional.png"),
        ("DSE Geography/CP3/CP3 DBQ/Figure 2a Green blast furnace.png", "diagram-green-blast-furnace.png"),
        ("DSE Geography/CP3/CP3 DBQ/Figure 2b Hydrogen direct reduced iron.png", "diagram-hydrogen-dri.png"),
        ("DSE Geography/CP3/CP3 DBQ/Figure 2c Electric arc furnace.png", "diagram-electric-arc-furnace.png"),
        ("DSE Geography/CP3/Fig 1 Technology redraws the map (2020s).png", "diagram-tech-redraws-map.png"),
        ("DSE Geography/CP3/Fig 2 Multi-point production IT industry.png", "diagram-it-multipoint-production.png"),
        ("DSE Geography/CP3/Research/AI-era IT demand - world map and trends FY2026.png", "map-ai-it-demand-2026.png"),
        ("DSE Geography/CP3/Research/IT hardware assembly - where it is moving FY2026.png", "map-it-hardware-assembly-2026.png"),
    ],
    "cp5": [
        ("DSE Geography/CP5/images/aqueduct.jpg", "aqueduct.jpg"),
        ("DSE Geography/CP5/images/furrow.jpg", "furrow.jpg"),
        ("DSE Geography/CP5/images/harvester.jpg", "harvester.jpg"),
        ("DSE Geography/CP5/images/hydro.jpg", "hydro.jpg"),
        ("DSE Geography/CP5/images/salinity.jpg", "salinity.jpg"),
        ("DSE Geography/CP5/images/algal.jpg", "algal.jpg"),
        ("DSE Geography/CP5/images/spraying.jpg", "spraying.jpg"),
        ("DSE Geography/CP5/images/tissue.jpg", "tissue.jpg"),
    ],
    "cp6": [
        ("DSE Geography/CP6/Concepts/Fig 3 Nutrient cycle - closed and open after deforestation.png", "diagram-nutrient-cycle-closed-open.png"),
        ("DSE Geography/CP6/Fig 1 Deforestation rate by region 1990-2025.png", "chart-deforestation-by-region.png"),
        ("DSE Geography/CP6/Fig 2 Brazil Amazon deforestation rate 2012-2024.png", "chart-amazon-deforestation.png"),
        ("DSE Geography/Indonesia active fire locations Oct 2026.png", "map-indonesia-active-fires-2026.png"),
        ("DSE Geography/Indonesia land use Oct 2026.png", "map-indonesia-land-use-2026.png"),
    ],
    "ep1": [
        ("DSE Geography/Geology of Hong Kong - infographic.png", "infographic-hk-geology.png"),
        ("DSE Geography/Geology of Hong Kong - rock distribution.png", "map-hk-rock-distribution.png"),
        ("DSE Geography/EP1/figures/EP1 Fig1 - marble belt and statutory control zones (NW New Territories).png", "map-hk-marble-control-zones.png"),
        ("DSE Geography/EP1/figures/EP1 Fig2 - metamorphism, dissolution and the foundation limit (section).png", "diagram-marble-dissolution-section.png"),
    ],
}

for sub in ["cp1", "cp2", "cp3", "cp4", "cp5", "cp6", "cp7", "ep1", "maps_gis", "fieldwork"]:
    (ASSETS / sub).mkdir(parents=True, exist_ok=True)

copied = 0
missing = []
total_bytes = 0

for mod, pairs in CURATED_MAP.items():
    for src_rel, dst_name in pairs:
        src = VAULT / src_rel
        dst = ASSETS / mod / dst_name
        if not src.exists():
            missing.append(str(src))
            continue
        shutil.copy2(src, dst)
        # Optimize with sips: max 1100px for PNGs, 1200px @ 80% for JPGs
        ext = dst.suffix.lower()
        if ext in (".jpg", ".jpeg"):
            cmd = ["/usr/bin/sips", "-Z", "1200", "-s", "formatOptions", "80", str(dst)]
        else:
            cmd = ["/usr/bin/sips", "-Z", "1100", str(dst)]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        sz = dst.stat().st_size
        total_bytes += sz
        copied += 1

print(f"Copied & optimized: {copied} files, total {total_bytes / (1024*1024):.2f} MB")
if missing:
    print("MISSING:")
    for m in missing:
        print(" ", m)
