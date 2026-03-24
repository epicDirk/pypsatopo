import html
import colorsys
from .config import *
from .models import *
from .config import logger


def _represent_components(buses, carriers, negative_efficiency, broken_missing, carrier_color, context):

    result = list()
    result_buses = list()
    result_generators = list()
    result_loads = list()
    result_stores = list()
    result_storage_units = list()
    result_links = list()
    result_multi_link_trunks = list()
    result_multi_link_branches = list()
    result_lines = list()


    # add carrier color table
    if carrier_color:
        if isinstance(carrier_color, bool) and carrier_color:
            hue = 1.0 / (len(carriers) + 1)
            i = 0
            for key in carriers.keys():
                red, green, blue = colorsys.hsv_to_rgb(hue * i, 1.0, 1.0)
                carriers[key] = "#%02x%02x%02x" % (int(255 * red), int(255 * green), int(255 * blue))
                i += 1
        else:   # dictionary
            carriers = carrier_color
        result.append("   // carrier color table")
        result.append("   \"Carrier Color Table\" [shape = \"none\" label = <")
        result.append("      <table border = \"0\" cellborder = \"1\" cellspacing = \"0\" cellpadding = \"5\">")
        result.append("         <tr>")
        result.append("            <td width = \"110\" bgcolor = \"grey90\"><font color = \"black\"><b>CARRIER</b></font></td><td width = \"130\" bgcolor = \"grey92\"><font color = \"black\"><b>COLOR</b></font></td>")
        result.append("         </tr>")
        for key, value in carriers.items():
            result.append("         <tr>")
            result.append("            <td width = \"110\">%s</td><td width = \"130\" bgcolor = \"%s\"></td>" % (key, value))
            result.append("         </tr>")
        result.append("      </table>")
        result.append("   >];")
        result.append("")


    # get component DOT representations
    bus_representation = DOT_REPRESENTATION["BUS"]
    missing_bus_representation = DOT_REPRESENTATION["MISSING_BUS"]
    generator_representation = DOT_REPRESENTATION["GENERATOR"]
    load_representation = DOT_REPRESENTATION["LOAD"]
    store_representation = DOT_REPRESENTATION["STORE"]
    storage_unit_representation = DOT_REPRESENTATION["STORAGE_UNIT"]
    link_representation = DOT_REPRESENTATION["LINK"]
    broken_link_representation = DOT_REPRESENTATION["BROKEN_LINK"]
    bidirectional_link_representation = DOT_REPRESENTATION["BIDIRECTIONAL_LINK"]
    broken_bidirectional_link_representation = DOT_REPRESENTATION["BROKEN_BIDIRECTIONAL_LINK"]
    multi_link_point_representation = DOT_REPRESENTATION["MULTI_LINK_POINT"]
    multi_link_trunk_representation = DOT_REPRESENTATION["MULTI_LINK_TRUNK"]
    broken_multi_link_trunk_representation = DOT_REPRESENTATION["BROKEN_MULTI_LINK_TRUNK"]
    multi_link_branch_representation = DOT_REPRESENTATION["MULTI_LINK_BRANCH"]
    broken_multi_link_branch_representation = DOT_REPRESENTATION["BROKEN_MULTI_LINK_BRANCH"]
    line_representation = DOT_REPRESENTATION["LINE"]
    broken_line_representation = DOT_REPRESENTATION["BROKEN_LINE"]


    # loop through existing buses
    for bus, values in buses.items():

        # represent bus in DOT
        if values.missing:
            if values.selected:
                result_buses.append(missing_bus_representation % (bus, TEXT_COLOR, html.escape(bus), bus, values.generators_count, values.loads_count, values.stores_count, values.storage_units_count, values.incoming_links_count, values.outgoing_links_count, values.lines_count, values.unit, BUS_MINIMUM_WIDTH, BUS_THICKNESS, BROKEN_MISSING_COLOR))
            elif context and broken_missing:
                result_buses.append(missing_bus_representation % (bus, FADED_TEXT_COLOR, html.escape(bus), bus, values.generators_count, values.loads_count, values.stores_count, values.storage_units_count, values.incoming_links_count, values.outgoing_links_count, values.lines_count, values.unit, BUS_MINIMUM_WIDTH, BUS_THICKNESS, FADED_COMPONENT_COLOR))
        else:
            if values.selected:
                bus_color = carriers[values.carrier] if values.carrier in carriers else BUS_COLOR
                result_buses.append(bus_representation % (bus, TEXT_COLOR, html.escape(bus), bus, values.carrier, values.unit, values.generators_count, values.loads_count, values.stores_count, values.storage_units_count, values.incoming_links_count, values.outgoing_links_count, values.lines_count, values.p_time_series, values.unit, BUS_MINIMUM_WIDTH, BUS_THICKNESS, bus_color))
            elif context:
                result_buses.append(bus_representation % (bus, FADED_TEXT_COLOR, html.escape(bus), bus, values.carrier, values.unit, values.generators_count, values.loads_count, values.stores_count, values.storage_units_count, values.incoming_links_count, values.outgoing_links_count, values.lines_count, values.p_time_series, values.unit, BUS_MINIMUM_WIDTH, BUS_THICKNESS, FADED_COMPONENT_COLOR))


        # represent generators (attached to the bus) in DOT
        generators = values.generators
        for gen in generators:
            if gen.selected:
                generator_color = carriers[gen.carrier] if gen.carrier in carriers else GENERATOR_COLOR
                result_generators.append(generator_representation % (gen.name, TEXT_COLOR, html.escape(gen.name), gen.name, bus, gen.carrier, gen.p_nom_extendable, gen.p_nom, gen.unit, gen.p_set, gen.unit, gen.efficiency, gen.capital_cost, gen.unit, gen.marginal_cost, gen.unit, gen.p_nom_opt, gen.unit, gen.p_time_series, gen.unit, GENERATOR_MINIMUM_WIDTH, GENERATOR_THICKNESS, generator_color, gen.name, bus, LINK_THICKNESS, generator_color))
            elif context and (not values.missing or broken_missing):
                result_generators.append(generator_representation % (gen.name, FADED_TEXT_COLOR, html.escape(gen.name), gen.name, bus, gen.carrier, gen.p_nom_extendable, gen.p_nom, gen.unit, gen.p_set, gen.unit, gen.efficiency, gen.capital_cost, gen.unit, gen.marginal_cost, gen.unit, gen.p_nom_opt, gen.unit, gen.p_time_series, gen.unit, GENERATOR_MINIMUM_WIDTH, GENERATOR_THICKNESS, FADED_COMPONENT_COLOR, gen.name, bus, LINK_THICKNESS, FADED_COMPONENT_COLOR))


        # represent loads (attached to the bus) in DOT
        loads = values.loads
        for ld in loads:
            if ld.selected:
                load_color = carriers[ld.carrier] if ld.carrier in carriers else LOAD_COLOR
                result_loads.append(load_representation % (ld.name, TEXT_COLOR, html.escape(ld.name), ld.name, bus, ld.carrier, ld.p_set, ld.unit, LOAD_MINIMUM_WIDTH, LOAD_MINIMUM_HEIGHT, LOAD_THICKNESS, load_color, bus, ld.name, LINK_THICKNESS, load_color))
            elif context and (not values.missing or broken_missing):
                result_loads.append(load_representation % (ld.name, FADED_TEXT_COLOR, html.escape(ld.name), ld.name, bus, ld.carrier, ld.p_set, ld.unit, LOAD_MINIMUM_WIDTH, LOAD_MINIMUM_HEIGHT, LOAD_THICKNESS, FADED_COMPONENT_COLOR, bus, ld.name, LINK_THICKNESS, FADED_COMPONENT_COLOR))


        # represent stores (attached to the bus) in DOT
        stores = values.stores
        for st in stores:
            if st.selected:
                store_color = carriers[st.carrier] if st.carrier in carriers else STORE_COLOR
                result_stores.append(store_representation % (st.name, TEXT_COLOR, html.escape(st.name), st.name, bus, st.carrier, st.e_nom_extendable, st.e_nom, st.unit, st.p_set, st.unit, st.e_cyclic, st.capital_cost, st.unit, st.marginal_cost, st.unit, st.e_nom_opt, st.unit, st.e_time_series, st.unit, st.p_time_series, st.unit, STORE_MINIMUM_WIDTH, STORE_THICKNESS, store_color, bus, st.name, LINK_THICKNESS, store_color))
            elif context and (not values.missing or broken_missing):
                result_stores.append(store_representation % (st.name, FADED_TEXT_COLOR, html.escape(st.name), st.name, bus, st.carrier, st.e_nom_extendable, st.e_nom, st.unit, st.p_set, st.unit, st.e_cyclic, st.capital_cost, st.unit, st.marginal_cost, st.unit, st.e_nom_opt, st.unit, st.e_time_series, st.unit, st.p_time_series, st.unit, STORE_MINIMUM_WIDTH, STORE_THICKNESS, FADED_COMPONENT_COLOR, bus, st.name, LINK_THICKNESS, FADED_COMPONENT_COLOR))


        # represent storage units (attached to the bus) in DOT
        storage_units = values.storage_units
        for su in storage_units:
            if su.selected:
                storage_unit_color = carriers[su.carrier] if su.carrier in carriers else STORAGE_UNIT_COLOR
                result_storage_units.append(storage_unit_representation % (su.name, TEXT_COLOR, html.escape(su.name), su.name, bus, su.carrier, su.p_nom_extendable, su.p_nom, su.unit, su.p_set, su.unit, su.cyclic_state_charge, su.capital_cost, su.unit, su.marginal_cost, su.unit, su.p_nom_opt, su.unit, su.p_time_series, su.unit, STORAGE_UNIT_MINIMUM_WIDTH, STORAGE_UNIT_THICKNESS, storage_unit_color, bus, su.name, LINK_THICKNESS, storage_unit_color))
            elif context and (not values.missing or broken_missing):
                result_storage_units.append(storage_unit_representation % (su.name, FADED_TEXT_COLOR, html.escape(su.name), su.name, bus, su.carrier, su.p_nom_extendable, su.p_nom, su.unit, su.p_set, su.unit, su.cyclic_state_charge, su.capital_cost, su.unit, su.marginal_cost, su.unit, su.p_nom_opt, su.unit, su.p_time_series, su.unit, STORAGE_UNIT_MINIMUM_WIDTH, STORAGE_UNIT_THICKNESS, FADED_COMPONENT_COLOR, bus, su.name, LINK_THICKNESS, FADED_COMPONENT_COLOR))

        # represent links (attached to the bus) in DOT
        links = values.links
        for lnk in links:
            if lnk.missing:
                if broken_missing:
                    if lnk.selected:
                        if lnk.bidirectional:
                            if lnk.direction:
                                result_links.append(broken_bidirectional_link_representation % (bus, lnk.bus_to, TEXT_COLOR, html.escape(lnk.name), "%s (broken)" % lnk.name, "%s (bus0)" % bus, "%s (bus1)" % lnk.bus_to, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.capital_cost, lnk.marginal_cost, LINK_THICKNESS, BROKEN_MISSING_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                            else:
                                result_links.append(broken_bidirectional_link_representation % (lnk.bus_to, bus, TEXT_COLOR, html.escape(lnk.name), "%s (broken)" % lnk.name, "%s (bus0)" % lnk.bus_to, "%s (bus1)" % bus, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.capital_cost, lnk.marginal_cost, LINK_THICKNESS, BROKEN_MISSING_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        elif negative_efficiency or lnk.efficiency >= 0:
                            if lnk.direction:
                                result_links.append(broken_link_representation % (bus, lnk.bus_to, TEXT_COLOR, html.escape(lnk.name), "%s (broken)" % lnk.name, "%s (bus0)" % bus, "%s (bus1)" % lnk.bus_to, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, "p0", "p1", LINK_THICKNESS, BROKEN_MISSING_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                            else:
                                result_links.append(broken_link_representation % (lnk.bus_to, bus, TEXT_COLOR, html.escape(lnk.name), "%s (broken)" % lnk.name, "%s (bus0)" % lnk.bus_to, "%s (bus1)" % bus, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, "p0", "p1", LINK_THICKNESS, BROKEN_MISSING_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        else:
                            if lnk.direction:
                                result_links.append(broken_link_representation % (lnk.bus_to, bus, TEXT_COLOR, html.escape(lnk.name), "%s (broken & inverted)" % lnk.name, "%s (bus1)" % lnk.bus_to, "%s (bus0)" % bus, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, -lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, "p1", "p0", LINK_THICKNESS, BROKEN_MISSING_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                            else:
                                result_links.append(broken_link_representation % (bus, lnk.bus_to, TEXT_COLOR, html.escape(lnk.name), "%s (broken & inverted)" % lnk.name, "%s (bus0)" % bus, "%s (bus1)" % lnk.bus_to, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, -lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, "p1", "p0", LINK_THICKNESS, BROKEN_MISSING_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                    elif context:
                        if lnk.bidirectional:
                            if lnk.direction:
                                result_links.append(broken_bidirectional_link_representation % (bus, lnk.bus_to, FADED_TEXT_COLOR, html.escape(lnk.name), "%s (broken)" % lnk.name, "%s (bus0)" % bus, "%s (bus1)" % lnk.bus_to, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.capital_cost, lnk.marginal_cost, LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                            else:
                                result_links.append(broken_bidirectional_link_representation % (lnk.bus_to, bus, FADED_TEXT_COLOR, html.escape(lnk.name), "%s (broken)" % lnk.name, "%s (bus0)" % lnk.bus_to, "%s (bus1)" % bus, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.capital_cost, lnk.marginal_cost, LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        elif negative_efficiency or lnk.efficiency >= 0:
                            if lnk.direction:
                                result_links.append(broken_link_representation % (bus, lnk.bus_to, FADED_TEXT_COLOR, html.escape(lnk.name), "%s (broken)" % lnk.name, "%s (bus0)" % bus, "%s (bus1)" % lnk.bus_to, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, "p0", "p1", LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                            else:
                                result_links.append(broken_link_representation % (lnk.bus_to, bus, FADED_TEXT_COLOR, html.escape(lnk.name), "%s (broken)" % lnk.name, "%s (bus0)" % lnk.bus_to, "%s (bus1)" % bus, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, "p0", "p1", LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        else:
                            if lnk.direction:
                                result_links.append(broken_link_representation % (lnk.bus_to, bus, FADED_TEXT_COLOR, html.escape(lnk.name), "%s (broken & inverted)" % lnk.name, "%s (bus1)" % lnk.bus_to, "%s (bus0)" % bus, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, -lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, "p1", "p0", LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                            else:
                                result_links.append(broken_link_representation % (bus, lnk.bus_to, FADED_TEXT_COLOR, html.escape(lnk.name), "%s (broken & inverted)" % lnk.name, "%s (bus0)" % bus, "%s (bus1)" % lnk.bus_to, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, -lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, "p1", "p0", LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
            else:
                if lnk.selected:
                    if lnk.bidirectional:
                        if lnk.direction:
                            result_links.append(bidirectional_link_representation % (bus, lnk.bus_to, TEXT_COLOR, html.escape(lnk.name), lnk.name, "%s (bus0)" % bus, "%s (bus1)" % lnk.bus_to, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.capital_cost, lnk.marginal_cost, lnk.p_nom_opt, lnk.p0_time_series, lnk.p1_time_series, LINK_THICKNESS, LINK_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        else:
                            result_links.append(bidirectional_link_representation % (lnk.bus_to, bus, TEXT_COLOR, html.escape(lnk.name), lnk.name, "%s (bus0)" % lnk.bus_to, "%s (bus1)" % bus, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.capital_cost, lnk.marginal_cost, lnk.p_nom_opt, lnk.p0_time_series, lnk.p1_time_series, LINK_THICKNESS, LINK_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                    elif negative_efficiency or lnk.efficiency >= 0:
                        if lnk.direction:
                            result_links.append(link_representation % (bus, lnk.bus_to, TEXT_COLOR, html.escape(lnk.name), lnk.name, "%s (bus0)" % bus, "%s (bus1)" % lnk.bus_to, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, lnk.p_nom_opt, "p0", lnk.p0_time_series, "p1", lnk.p1_time_series, LINK_THICKNESS, LINK_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        else:
                            result_links.append(link_representation % (lnk.bus_to, bus, TEXT_COLOR, html.escape(lnk.name), lnk.name, "%s (bus0)" % lnk.bus_to, "%s (bus1)" % bus, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, lnk.p_nom_opt, "p0", lnk.p0_time_series, "p1", lnk.p1_time_series, LINK_THICKNESS, LINK_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                    else:
                        if lnk.direction:
                            result_links.append(link_representation % (lnk.bus_to, bus, TEXT_COLOR, html.escape(lnk.name), "%s (inverted)" % lnk.name, "%s (bus1)" % lnk.bus_to, "%s (bus0)" % bus, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, -lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, lnk.p_nom_opt, "p1", lnk.p1_time_series, "p0", lnk.p0_time_series, LINK_THICKNESS, LINK_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        else:
                            result_links.append(link_representation % (bus, lnk.bus_to, TEXT_COLOR, html.escape(lnk.name), "%s (inverted)" % lnk.name, "%s (bus1)" % bus, "%s (bus0)" % lnk.bus_to, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, -lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, lnk.p_nom_opt, "p1", lnk.p1_time_series, "p0", lnk.p0_time_series, LINK_THICKNESS, LINK_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                elif context:
                    if lnk.bidirectional:
                        if lnk.direction:
                            result_links.append(bidirectional_link_representation % (bus, lnk.bus_to, FADED_TEXT_COLOR, html.escape(lnk.name), lnk.name, "%s (bus0)" % bus, "%s (bus1)" % lnk.bus_to, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.capital_cost, lnk.marginal_cost, lnk.p_nom_opt, lnk.p0_time_series, lnk.p1_time_series, LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        else:
                            result_links.append(bidirectional_link_representation % (lnk.bus_to, bus, FADED_TEXT_COLOR, html.escape(lnk.name), lnk.name, "%s (bus0)" % lnk.bus_to, "%s (bus1)" % bus, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.capital_cost, lnk.marginal_cost, lnk.p_nom_opt, lnk.p0_time_series, lnk.p1_time_series, LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                    elif negative_efficiency or lnk.efficiency >= 0:
                        if lnk.direction:
                            result_links.append(link_representation % (bus, lnk.bus_to, FADED_TEXT_COLOR, html.escape(lnk.name), lnk.name, "%s (bus0)" % bus, "%s (bus1)" % lnk.bus_to, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, lnk.p_nom_opt, "p0", lnk.p0_time_series, "p1", lnk.p1_time_series, LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        else:
                            result_links.append(link_representation % (lnk.bus_to, bus, FADED_TEXT_COLOR, html.escape(lnk.name), lnk.name, "%s (bus0)" % lnk.bus_to, "%s (bus1)" % bus, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, lnk.p_nom_opt, "p0", lnk.p0_time_series, "p1", lnk.p1_time_series, LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                    else:
                        if lnk.direction:
                            result_links.append(link_representation % (lnk.bus_to, bus, FADED_TEXT_COLOR, html.escape(lnk.name), "%s (inverted)" % lnk.name, "%s (bus1)" % lnk.bus_to, "%s (bus0)" % bus, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, -lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, lnk.p_nom_opt, "p1", lnk.p1_time_series, "p0", lnk.p0_time_series, LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        else:
                            result_links.append(link_representation % (bus, lnk.bus_to, FADED_TEXT_COLOR, html.escape(lnk.name), "%s (inverted)" % lnk.name, "%s (bus1)" % bus, "%s (bus0)" % lnk.bus_to, lnk.carrier, lnk.p_nom_extendable, lnk.p_nom, -lnk.efficiency, lnk.capital_cost, lnk.marginal_cost, lnk.p_nom_opt, lnk.p0_time_series, lnk.p1_time_series, LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))


        # represent multi-link trunks (attached to the bus) in DOT
        multi_link_trunks = values.multi_link_trunks
        for trunk in multi_link_trunks:
            not_missing = trunk.count - trunk.missing_count
            #bus_to = "1 bus (%d missing)" % missing if not_missing == 1 else "%d buses (%d missing)" % (not_missing, missing)
            if not_missing == 0:
                if broken_missing:
                    bus_to_str = "\n".join(trunk.bus_to)
                    bus_to_eff_str = "\n".join(trunk.bus_to_efficiencies)
                    if trunk.selected:
                        result_multi_link_trunks.append(multi_link_point_representation % (trunk.name, TEXT_COLOR, html.escape(trunk.name), "%s (broken)" % trunk.name, bus, bus_to_str, bus_to_eff_str, trunk.carrier, trunk.p_nom_extendable, trunk.p_nom, trunk.capital_cost, trunk.marginal_cost, trunk.p_nom_opt, trunk.p0_time_series, MULTI_LINK_POINT_WIDTH, BROKEN_MISSING_COLOR))
                        result_multi_link_trunks.append(broken_multi_link_trunk_representation % (bus, trunk.name, TEXT_COLOR, html.escape(trunk.name), trunk.name, bus, bus_to_str, bus_to_eff_str, trunk.carrier, trunk.p_nom_extendable, trunk.p_nom, trunk.capital_cost, trunk.marginal_cost, LINK_THICKNESS, BROKEN_MISSING_COLOR))
                    elif context:
                        result_multi_link_trunks.append(multi_link_point_representation % (trunk.name, FADED_TEXT_COLOR, html.escape(trunk.name), "%s (broken)" % trunk.name, bus, bus_to_str, bus_to_eff_str, trunk.carrier, trunk.p_nom_extendable, trunk.p_nom, trunk.capital_cost, trunk.marginal_cost, trunk.p_nom_opt, trunk.p0_time_series, MULTI_LINK_POINT_WIDTH, FADED_COMPONENT_COLOR))
                        result_multi_link_trunks.append(broken_multi_link_trunk_representation % (bus, trunk.name, FADED_TEXT_COLOR, html.escape(trunk.name), "%s (broken)" % trunk.name, bus, bus_to_str, bus_to_eff_str, trunk.carrier, trunk.p_nom_extendable, trunk.p_nom, trunk.capital_cost, trunk.marginal_cost, trunk.p_nom_opt, LINK_THICKNESS, FADED_COMPONENT_COLOR))
            else:
                bus_to_str = "\n".join(trunk.bus_to) if broken_missing else "\n".join(trunk.bus_to[:not_missing])
                bus_to_eff_str = "\n".join(trunk.bus_to_efficiencies) if broken_missing else "\n".join(trunk.bus_to_efficiencies[:not_missing])
                if trunk.selected:
                    result_multi_link_trunks.append(multi_link_point_representation % (trunk.name, TEXT_COLOR, html.escape(trunk.name), trunk.name, bus, bus_to_str, bus_to_eff_str, trunk.carrier, trunk.p_nom_extendable, trunk.p_nom, trunk.capital_cost, trunk.marginal_cost, trunk.p_nom_opt, trunk.p0_time_series, MULTI_LINK_POINT_WIDTH, LINK_COLOR))
                    result_multi_link_trunks.append(multi_link_trunk_representation % (bus, trunk.name, TEXT_COLOR, html.escape(trunk.name), trunk.name, bus, bus_to_str, bus_to_eff_str, trunk.carrier, trunk.p_nom_extendable, trunk.p_nom, trunk.capital_cost, trunk.marginal_cost, trunk.p_nom_opt, trunk.p0_time_series, LINK_THICKNESS, LINK_COLOR))
                elif context:
                    result_multi_link_trunks.append(multi_link_point_representation % (trunk.name, FADED_TEXT_COLOR, html.escape(trunk.name), trunk.name, bus, bus_to_str, bus_to_eff_str, trunk.carrier, trunk.p_nom_extendable, trunk.p_nom, trunk.capital_cost, trunk.marginal_cost, trunk.p_nom_opt, trunk.p0_time_series, MULTI_LINK_POINT_WIDTH, FADED_COMPONENT_COLOR))
                    result_multi_link_trunks.append(multi_link_trunk_representation % (bus, trunk.name, FADED_TEXT_COLOR, html.escape(trunk.name), trunk.name, bus, bus_to_str, bus_to_eff_str, trunk.carrier, trunk.p_nom_extendable, trunk.p_nom, trunk.capital_cost, trunk.marginal_cost, trunk.p_nom_opt, trunk.p0_time_series, LINK_THICKNESS, FADED_COMPONENT_COLOR))


        # process multi-link branches (attached to the bus)
        multi_link_branches = values.multi_link_branches
        for branch in multi_link_branches:
            if values.missing or buses[branch.bus_to].missing:
                if broken_missing:
                    if branch.selected:
                        if negative_efficiency or branch.efficiency >= 0:
                            if True:
                                result_multi_link_branches.append(broken_multi_link_branch_representation % ("%s (multi-link)" % branch.name, "%s (bus)" % branch.bus_to, TEXT_COLOR, html.escape(branch.name), "%s (broken)" % branch.name, "%s (bus0)" % bus, "%s (%s)" % (branch.bus_to, branch.bus_value), branch.carrier, branch.p_nom_extendable, branch.p_nom, branch.efficiency, branch.capital_cost, branch.marginal_cost, "p0", branch.p0_time_series, branch.px, "N/A", LINK_THICKNESS, BROKEN_MISSING_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        else:
                            if True:
                                result_multi_link_branches.append(broken_multi_link_branch_representation % ("%s (bus)" % branch.bus_to, "%s (multi-link)" % branch.name, TEXT_COLOR, html.escape(branch.name), "%s (broken & inverted)" % branch.name, "%s (%s)" % (branch.bus_to, branch.bus_value), "%s (bus0)" % bus, branch.carrier, branch.p_nom_extendable, branch.p_nom, -branch.efficiency, branch.capital_cost, branch.marginal_cost, branch.px, "N/A", "p0", branch.p0_time_series, LINK_THICKNESS, BROKEN_MISSING_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                    elif context:
                        if negative_efficiency or branch.efficiency >= 0:
                            if True:
                                result_multi_link_branches.append(broken_multi_link_branch_representation % ("%s (multi-link)" % branch.name, "%s (bus)" % branch.bus_to, FADED_TEXT_COLOR, html.escape(branch.name), "%s (broken)" % branch.name, "%s (bus0)" % bus, "%s (%s)" % (branch.bus_to, branch.bus_value), branch.carrier, branch.p_nom_extendable, branch.p_nom, branch.efficiency, branch.capital_cost, branch.marginal_cost, "p0", branch.p0_time_series, branch.px, "N/A", LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        else:
                            if True:
                                result_multi_link_branches.append(broken_multi_link_branch_representation % ("%s (bus)" % branch.bus_to, "%s (multi-link)" % branch.name, FADED_TEXT_COLOR, html.escape(branch.name), "%s (broken & inverted)" % branch.name, "%s (%s)" % (branch.bus_to, branch.bus_value), "%s (bus0)" % bus, branch.carrier, branch.p_nom_extendable, branch.p_nom, -branch.efficiency, branch.capital_cost, branch.marginal_cost, branch.px, "N/A", "p0", branch.p0_time_series, LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
            else:
                if branch.selected:
                    if negative_efficiency or branch.efficiency >= 0:
                        if branch.direction:
                            result_multi_link_branches.append(multi_link_branch_representation % ("%s (multi-link)" % branch.name, "%s (bus)" % branch.bus_to, TEXT_COLOR, html.escape(branch.name), branch.name, "%s (bus0)" % bus, "%s (%s)" % (branch.bus_to, branch.bus_value), branch.carrier, branch.p_nom_extendable, branch.p_nom, branch.efficiency, branch.capital_cost, branch.marginal_cost, branch.p_nom_opt, "p0", branch.p0_time_series, branch.px, branch.px_time_series, LINK_THICKNESS, LINK_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        else:
                            result_multi_link_branches.append(multi_link_branch_representation % ("%s (multi-link)" % branch.name, "%s (bus)" % bus, TEXT_COLOR, html.escape(branch.name), branch.name, "%s (bus0)" % branch.bus_to, "%s (%s)" % (bus, branch.bus_value), branch.carrier, branch.p_nom_extendable, branch.p_nom, branch.efficiency, branch.capital_cost, branch.marginal_cost, branch.p_nom_opt, "p0", branch.p0_time_series, branch.px, branch.px_time_series, LINK_THICKNESS, LINK_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                    else:
                        if branch.direction:
                            result_multi_link_branches.append(multi_link_branch_representation % ("%s (bus)" % branch.bus_to, "%s (multi-link)" % branch.name, TEXT_COLOR, html.escape(branch.name), "%s (inverted)" % branch.name, "%s (%s)" % (branch.bus_to, branch.bus_value), "%s (bus0)" % bus, branch.carrier, branch.p_nom_extendable, branch.p_nom, -branch.efficiency, branch.capital_cost, branch.marginal_cost, branch.p_nom_opt, branch.px, branch.px_time_series, "p0", branch.p0_time_series, LINK_THICKNESS, LINK_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        else:
                            result_multi_link_branches.append(multi_link_branch_representation % ("%s (bus)" % bus, "%s (multi-link)" % branch.name, TEXT_COLOR, html.escape(branch.name), "%s (inverted)" % branch.name, "%s (%s)" % (bus, branch.bus_value), "%s (bus0)" % branch.bus_to, branch.carrier, branch.p_nom_extendable, branch.p_nom, -branch.efficiency, branch.capital_cost, branch.marginal_cost, branch.p_nom_opt, branch.px, branch.px_time_series, "p0", branch.p0_time_series, LINK_THICKNESS, LINK_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                elif context:
                    if negative_efficiency or branch.efficiency >= 0:
                        if branch.direction:
                            result_multi_link_branches.append(multi_link_branch_representation % ("%s (multi-link)" % branch.name, "%s (bus)" % branch.bus_to, FADED_TEXT_COLOR, html.escape(branch.name), branch.name, "%s (bus0)" % bus, "%s (%s)" % (branch.bus_to, branch.bus_value), branch.carrier, branch.p_nom_extendable, branch.p_nom, branch.efficiency, branch.capital_cost, branch.marginal_cost, branch.p_nom_opt, "p0", branch.p0_time_series, branch.px, branch.px_time_series, LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        else:
                            result_multi_link_branches.append(multi_link_branch_representation % ("%s (multi-link)" % branch.name, "%s (bus)" % bus, FADED_TEXT_COLOR, html.escape(branch.name), branch.name, "%s (bus0)" % branch.bus_to, "%s (%s)" % (bus, branch.bus_value), branch.carrier, branch.p_nom_extendable, branch.p_nom, branch.efficiency, branch.capital_cost, branch.marginal_cost, branch.p_nom_opt, "p0", branch.p0_time_series, branch.px, branch.px_time_series, LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                    else:
                        if branch.direction:
                            result_multi_link_branches.append(multi_link_branch_representation % ("%s (bus)" % branch.bus_to, "%s (multi-link)" % branch.name, FADED_TEXT_COLOR, html.escape(branch.name), "%s (inverted)" % branch.name, "%s (%s)" % (branch.bus_to, branch.bus_value), "%s (bus0)" % bus, branch.carrier, branch.p_nom_extendable, branch.p_nom, -branch.efficiency, branch.capital_cost, branch.marginal_cost, branch.p_nom_opt, branch.px, branch.px_time_series, "p0", branch.p0_time_series, LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))
                        else:
                            result_multi_link_branches.append(multi_link_branch_representation % ("%s (bus)" % bus, "%s (multi-link)" % branch.name, FADED_TEXT_COLOR, html.escape(branch.name), "%s (inverted)" % branch.name, "%s (%s)" % (bus, branch.bus_value), "%s (bus0)" % branch.bus_to, branch.carrier, branch.p_nom_extendable, branch.p_nom, -branch.efficiency, branch.capital_cost, branch.marginal_cost, branch.p_nom_opt, branch.px, branch.px_time_series, "p0", branch.p0_time_series, LINK_THICKNESS, FADED_COMPONENT_COLOR, LINK_ARROW_SHAPE, LINK_ARROW_SIZE))


        # represent lines (attached to the bus) in DOT
        lines = values.lines
        for ln in lines:
            if ln.missing:
                if broken_missing:
                    if ln.selected:
                        if ln.direction:
                            result_lines.append(broken_line_representation % (bus, ln.bus1, TEXT_COLOR, html.escape(ln.name), "%s (broken)" % ln.name, bus, ln.bus1, ln.carrier, ln.s_nom_extendable, ln.s_nom, ln.capital_cost, LINE_THICKNESS, BROKEN_MISSING_COLOR, LINE_ARROW_SHAPE, LINE_ARROW_SHAPE, LINE_ARROW_SIZE))
                        else:
                            result_lines.append(broken_line_representation % (ln.bus1, bus, TEXT_COLOR, html.escape(ln.name), "%s (broken)" % ln.name, ln.bus1, bus, ln.carrier, ln.s_nom_extendable, ln.s_nom, ln.capital_cost, LINE_THICKNESS, BROKEN_MISSING_COLOR, LINE_ARROW_SHAPE, LINE_ARROW_SHAPE, LINE_ARROW_SIZE))
                    elif context:
                        if ln.direction:
                            result_lines.append(broken_line_representation % (bus, ln.bus1, FADED_TEXT_COLOR, html.escape(ln.name), "%s (broken)" % ln.name, bus, ln.bus1, ln.carrier, ln.s_nom_extendable, ln.s_nom, ln.capital_cost, LINE_THICKNESS, FADED_COMPONENT_COLOR, LINE_ARROW_SHAPE, LINE_ARROW_SHAPE, LINE_ARROW_SIZE))
                        else:
                            result_lines.append(broken_line_representation % (ln.bus1, bus, FADED_TEXT_COLOR, html.escape(ln.name), "%s (broken)" % ln.name, ln.bus1, bus, ln.carrier, ln.s_nom_extendable, ln.s_nom, ln.capital_cost, LINE_THICKNESS, FADED_COMPONENT_COLOR, LINE_ARROW_SHAPE, LINE_ARROW_SHAPE, LINE_ARROW_SIZE))
            else:
                if ln.selected:
                    line_color = carriers[ln.carrier] if ln.carrier in carriers else LINE_COLOR
                    if ln.direction:
                        result_lines.append(line_representation % (bus, ln.bus1, TEXT_COLOR, html.escape(ln.name), ln.name, bus, ln.bus1, ln.carrier, ln.s_nom_extendable, ln.s_nom, ln.capital_cost, ln.s_nom_opt, ln.p0_time_series, ln.p1_time_series, LINE_THICKNESS, line_color, LINE_ARROW_SHAPE, LINE_ARROW_SHAPE, LINE_ARROW_SIZE))
                    else:
                        result_lines.append(line_representation % (ln.bus1, bus, TEXT_COLOR, html.escape(ln.name), ln.name, ln.bus1, bus, ln.carrier, ln.s_nom_extendable, ln.s_nom, ln.capital_cost, ln.s_nom_opt, ln.p0_time_series, ln.p1_time_series, LINE_THICKNESS, line_color, LINE_ARROW_SHAPE, LINE_ARROW_SHAPE, LINE_ARROW_SIZE))
                elif context:
                    if ln.direction:
                        result_lines.append(line_representation % (bus, ln.bus1, FADED_TEXT_COLOR, html.escape(ln.name), ln.name, bus, ln.bus1, ln.carrier, ln.s_nom_extendable, ln.s_nom, ln.capital_cost, ln.s_nom_opt, ln.p0_time_series, ln.p1_time_series, LINE_THICKNESS, FADED_COMPONENT_COLOR, LINE_ARROW_SHAPE, LINE_ARROW_SHAPE, LINE_ARROW_SIZE))
                    else:
                        result_lines.append(line_representation % (ln.bus1, bus, FADED_TEXT_COLOR, html.escape(ln.name), ln.name, ln.bus1, bus, ln.carrier, ln.s_nom_extendable, ln.s_nom, ln.capital_cost, ln.s_nom_opt, ln.p1_time_series, ln.p0_time_series, LINE_THICKNESS, FADED_COMPONENT_COLOR, LINE_ARROW_SHAPE, LINE_ARROW_SHAPE, LINE_ARROW_SIZE))


    # add buses to result
    result.append("   // buses (%d)" % len(result_buses))
    result.extend(result_buses)
    result.append("")


    # add generators to result
    result.append("   // generators (%d)" % len(result_generators))
    result.extend(result_generators)
    result.append("")


    # add loads to result
    result.append("   // loads (%d)" % len(result_loads))
    result.extend(result_loads)
    result.append("")


    # add stores to result
    result.append("   // stores (%d)" % len(result_stores))
    result.extend(result_stores)
    result.append("")


    # add storage units to result
    result.append("   // storage units (%d)" % len(result_storage_units))
    result.extend(result_storage_units)
    result.append("")


    # add links to result
    result.append("   // links (%d)" % len(result_links))
    result.extend(result_links)
    result.append("")


    # add multi-link trunks to result
    result.append("   // multi-link trunks (%d)" % (len(result_multi_link_trunks) / 2))
    result.extend(result_multi_link_trunks)
    result.append("")


    # add multi-link branches to result
    result.append("   // multi-link branches (%d)" % len(result_multi_link_branches))
    result.extend(result_multi_link_branches)
    result.append("")


    # add lines to result
    result.append("   // lines (%d)" % len(result_lines))
    result.extend(result_lines)


    return result, len(result_buses), len(result_generators), len(result_loads), len(result_stores), len(result_storage_units), len(result_links) + len(result_multi_link_trunks) / 2, len(result_lines)
