from collections import deque
from .config import logger
from .models import *


def _process_components(buses, bus_filter, generator_filter, load_filter, store_filter, storage_unit_filter, link_filter, line_filter, carrier_filter, negative_efficiency, broken_missing, carrier_color, context):
    """
    Parameters
    ----------
    buses : TYPE
        DESCRIPTION.
    bus_filter : TYPE
        DESCRIPTION.
    generator_filter : TYPE
        DESCRIPTION.
    load_filter : TYPE
        DESCRIPTION.
    store_filter : TYPE
        DESCRIPTION.
    storage_unit_filter : TYPE
        DESCRIPTION.
    link_filter : TYPE
        DESCRIPTION.
    line_filter : TYPE
        DESCRIPTION.
    carrier_filter : TYPE
        DESCRIPTION.
    negative_efficiency : TYPE
        DESCRIPTION.
    broken_missing : TYPE
        DESCRIPTION.
    carrier_color : TYPE
        DESCRIPTION.
    context : TYPE
        DESCRIPTION.

    Returns
    -------
    carriers : TYPE
        DESCRIPTION.
    """

    carriers = dict()


    # loop through existing buses
    for bus, values0 in buses.items():

        # process bus
        if (not values0.missing or broken_missing) and (not bus_filter or bus_filter.match(bus)) and (not carrier_filter or carrier_filter.match(values0.carrier)):
            if carrier_color:
                carrier = values0.carrier
                if carrier and carrier not in carriers:
                    carriers[carrier] = None
            values0.selected = True


        # process generators (attached to the bus)
        generators = values0.generators
        for gen in generators:
            if values0.selected and (not generator_filter or generator_filter.match(gen.name)) and (not carrier_filter or carrier_filter.match(gen.carrier)):
                if carrier_color:
                    if gen.carrier and gen.carrier not in carriers:
                        carriers[gen.carrier] = None
                gen.selected = True
                buses[bus].generators_count += 1
            elif context:
                buses[bus].generators_count += 1


        # process loads (attached to the bus)
        loads = values0.loads
        for ld in loads:
            if values0.selected and (not load_filter or load_filter.match(ld.name)) and (not carrier_filter or carrier_filter.match(ld.carrier)):
                if carrier_color:
                    if ld.carrier and ld.carrier not in carriers:
                        carriers[ld.carrier] = None
                ld.selected = True
                buses[bus].loads_count += 1
            elif context:
                buses[bus].loads_count += 1


        # process stores (attached to the bus)
        stores = values0.stores
        for st in stores:
            if values0.selected and (not store_filter or store_filter.match(st.name)) and (not carrier_filter or carrier_filter.match(st.carrier)):
                if carrier_color:
                    if st.carrier and st.carrier not in carriers:
                        carriers[st.carrier] = None
                st.selected = True
                buses[bus].stores_count += 1
            elif context:
                buses[bus].stores_count += 1


        # process storage units (attached to the bus)
        storage_units = values0.storage_units
        for su in storage_units:
            if values0.selected and (not storage_unit_filter or storage_unit_filter.match(su.name)) and (not carrier_filter or carrier_filter.match(su.carrier)):
                if carrier_color:
                    if su.carrier and su.carrier not in carriers:
                        carriers[su.carrier] = None
                su.selected = True
                buses[bus].storage_units_count += 1
            elif context:
                buses[bus].storage_units_count += 1


        # process links (attached to the bus)
        links = values0.links
        for lnk in links:
            if not lnk.missing or broken_missing:
                if values0.selected and (not bus_filter or bus_filter.match(lnk.bus_to)) and (not link_filter or link_filter.match(lnk.name)) and (not carrier_filter or carrier_filter.match(lnk.carrier)):
                    lnk.selected = True
                if lnk.selected or context:
                    if lnk.bidirectional:
                        buses[bus].incoming_links_count += 1
                        buses[bus].outgoing_links_count += 1
                        buses[lnk.bus_to].incoming_links_count += 1
                        buses[lnk.bus_to].outgoing_links_count += 1
                    elif negative_efficiency or lnk.efficiency >= 0:
                        if lnk.direction:
                            buses[bus].outgoing_links_count += 1
                            buses[lnk.bus_to].incoming_links_count += 1
                        else:
                            buses[bus].incoming_links_count += 1
                            buses[lnk.bus_to].outgoing_links_count += 1
                    else:
                        if lnk.direction:
                            buses[bus].incoming_links_count += 1
                            buses[lnk.bus_to].outgoing_links_count += 1
                        else:
                            buses[bus].outgoing_links_count += 1
                            buses[lnk.bus_to].incoming_links_count += 1


        # process multi-link trunks (attached to the bus)
        multi_link_trunks = values0.multi_link_trunks
        multi_link_branches = values0.multi_link_branches
        for trunk in multi_link_trunks:
            not_missing = trunk.count - trunk.missing_count
            if not_missing or broken_missing:
                if values0.selected and (not link_filter or link_filter.match(trunk.name)) and (not carrier_filter or carrier_filter.match(trunk.carrier)):
                    if bus_filter:
                        for branch in multi_link_branches:
                            if trunk.name == branch.name:
                                if not values0.missing and not buses[branch.bus_to].missing or broken_missing:
                                    if bus_filter.match(branch.bus_to):
                                        trunk.selected = True
                                        break
                    else:
                        trunk.selected = True


        # process multi-link branches (attached to the bus)
        for branch in multi_link_branches:
            if not values0.missing and not buses[branch.bus_to].missing or broken_missing:
                if values0.selected and (not bus_filter or bus_filter.match(branch.bus_to)) and (not link_filter or link_filter.match(branch.name)) and (not carrier_filter or carrier_filter.match(branch.carrier)):
                    branch.selected = True
                if branch.selected or context:
                    if negative_efficiency or branch.efficiency >= 0:
                        if branch.direction:
                            buses[bus].outgoing_links_count += 1
                            buses[branch.bus_to].incoming_links_count += 1
                        else:
                            buses[bus].incoming_links_count += 1
                            buses[branch.bus_to].outgoing_links_count += 1
                    else:
                        if branch.direction:
                            buses[bus].incoming_links_count += 1
                            buses[branch.bus_to].outgoing_links_count += 1
                        else:
                            buses[bus].outgoing_links_count += 1
                            buses[branch.bus_to].incoming_links_count += 1


        # process lines (attached to the bus)
        lines = values0.lines
        for ln in lines:
            if not ln.missing or broken_missing:
                if values0.selected and (not bus_filter or bus_filter.match(ln.bus1)) and (not line_filter or line_filter.match(ln.name)) and (not carrier_filter or carrier_filter.match(ln.carrier)):
                    if carrier_color:
                        if ln.carrier and ln.carrier not in carriers:
                            carriers[ln.carrier] = None
                    ln.selected = True
                if ln.selected or context:
                    buses[bus].lines_count += 1
                    buses[ln.bus1].lines_count += 1


    return carriers



def _focus(components, bus, neighbourhood, bus_filter, generator_filter, load_filter, store_filter, storage_unit_filter, link_filter, line_filter, carrier_filter, negative_efficiency, broken_missing, carrier_color, context, carriers):

    visited = set()
    queue = deque()


    # add initial bus and neighbourhood to queue
    queue.append((bus, neighbourhood))


    # process queue
    while queue:

        # retrieve bus and neighbourhood from queue
        bus, neighbourhood = queue.popleft()


        # check if bus has already been visited (processed)
        key = "%s (bus)" % bus
        if key in visited:
            continue
        visited.add(key)


        # display info message
        logger.info("Focusing on bus '%s'" % bus)


        # process bus
        values0 = components[bus]
        if len(visited) == 1 or ((not values0.missing or broken_missing) and (not bus_filter or bus_filter.match(bus))) and (not carrier_filter or carrier_filter.match(values0.carrier)):
            if carrier_color:
                carrier = values0.carrier
                if carrier and carrier not in carriers:
                    carriers[carrier] = None
            values0.selected = True


        # check if neighbourhood visiting reached the limit
        if neighbourhood == 0:
            continue


        # process generators (attached to the bus currently on focus)
        generators = values0.generators
        for gen in generators:
            if values0.selected and (not generator_filter or generator_filter.match(gen.name)) and (not carrier_filter or carrier_filter.match(gen.carrier)):
                if carrier_color:
                    if gen.carrier and gen.carrier not in carriers:
                        carriers[gen.carrier] = None
                gen.selected = True
                components[bus].generators_count += 1
            elif context:
                components[bus].generators_count += 1


        # process loads (attached to the bus currently on focus)
        loads = values0.loads
        for ld in loads:
            if values0.selected and (not load_filter or load_filter.match(ld.name)) and (not carrier_filter or carrier_filter.match(ld.carrier)):
                if carrier_color:
                    if ld.carrier and ld.carrier not in carriers:
                        carriers[ld.carrier] = None
                ld.selected = True
                components[bus].loads_count += 1
            elif context:
                components[bus].loads_count += 1


        # process stores (attached to the bus currently on focus)
        stores = values0.stores
        for st in stores:
            if values0.selected and (not store_filter or store_filter.match(st.name)) and (not carrier_filter or carrier_filter.match(st.carrier)):
                if carrier_color:
                    if st.carrier and st.carrier not in carriers:
                        carriers[st.carrier] = None
                st.selected = True
                components[bus].stores_count += 1
            elif context:
                components[bus].stores_count += 1


        # process storage units (attached to the bus currently on focus)
        storage_units = values0.storage_units
        for su in storage_units:
            if values0.selected and (not storage_unit_filter or storage_unit_filter.match(su.name)) and (not carrier_filter or carrier_filter.match(su.carrier)):
                if carrier_color:
                    if su.carrier and su.carrier not in carriers:
                        carriers[su.carrier] = None
                su.selected = True
                components[bus].storage_units_count += 1
            elif context:
                components[bus].storage_units_count += 1


        # process links (attached to the bus currently on focus)
        links = values0.links
        for lnk in links:
            key = "%s (link)" % lnk.name
            if key in visited:
                continue
            visited.add(key)
            if not lnk.missing or broken_missing:
                if values0.selected and (not bus_filter or bus_filter.match(lnk.bus_to)) and (not link_filter or link_filter.match(lnk.name)) and (not carrier_filter or carrier_filter.match(lnk.carrier)):
                    lnk.selected = True
                if lnk.selected or context:
                    if lnk.bidirectional:
                        components[bus].incoming_links_count += 1
                        components[bus].outgoing_links_count += 1
                        components[lnk.bus_to].incoming_links_count += 1
                        components[lnk.bus_to].outgoing_links_count += 1
                    elif negative_efficiency or lnk.efficiency >= 0:
                        if lnk.direction:
                            components[bus].outgoing_links_count += 1
                            components[lnk.bus_to].incoming_links_count += 1
                        else:
                            components[bus].incoming_links_count += 1
                            components[lnk.bus_to].outgoing_links_count += 1
                    else:
                        if lnk.direction:
                            components[bus].incoming_links_count += 1
                            components[lnk.bus_to].outgoing_links_count += 1
                        else:
                            components[bus].outgoing_links_count += 1
                            components[lnk.bus_to].incoming_links_count += 1
                    key = "%s (bus)" % lnk.bus_to
                    if key not in visited:
                        queue.append((lnk.bus_to, neighbourhood - 1))   # add neighbouring (adjacent) bus to queue


        # process multi-link trunks (attached to the bus currently on focus)
        multi_link_trunks = values0.multi_link_trunks
        multi_link_branches = values0.multi_link_branches
        for trunk in multi_link_trunks:
            not_missing = trunk.count - trunk.missing_count
            if not_missing or broken_missing:
                if values0.selected and (not link_filter or link_filter.match(trunk.name)) and (not carrier_filter or carrier_filter.match(trunk.carrier)):
                    if bus_filter:
                        for branch in multi_link_branches:
                            if trunk.name == branch.name:
                                if not values0.missing and not components[branch.bus_to].missing or broken_missing:
                                    if bus_filter.match(branch.bus_to):
                                        trunk.selected = True
                                        break
                    else:
                        trunk.selected = True


        # process multi-link branches (attached to the bus currently on focus)
        for branch in multi_link_branches:
            if not values0.missing and not components[branch.bus_to].missing or broken_missing:
                if values0.selected and (not bus_filter or bus_filter.match(branch.bus_to)) and (not link_filter or link_filter.match(branch.name)) and (not carrier_filter or carrier_filter.match(branch.carrier)):
                    branch.selected = True
                    if not branch.direction or neighbourhood > 1:
                        other_trunks = components[branch.bus_to].multi_link_trunks
                        if branch.index < len(other_trunks):
                            other_trunks[branch.index].selected = True
                if branch.selected or context:
                    if negative_efficiency or branch.efficiency >= 0:
                        if branch.direction:
                            components[bus].outgoing_links_count += 1
                            components[branch.bus_to].incoming_links_count += 1
                        else:
                            components[bus].incoming_links_count += 1
                            components[branch.bus_to].outgoing_links_count += 1
                    else:
                        if branch.direction:
                            components[bus].incoming_links_count += 1
                            components[branch.bus_to].outgoing_links_count += 1
                        else:
                            components[bus].outgoing_links_count += 1
                            components[branch.bus_to].incoming_links_count += 1
                    queue.append((branch.bus_to, neighbourhood - 1))   # add neighbouring (adjacent) bus to queue


        # process lines (attached to the bus currently on focus)
        lines = values0.lines
        for ln in lines:
            key = "%s (line)" % ln.name
            if key in visited:
                continue
            visited.add(key)
            if not ln.missing or broken_missing:
                if values0.selected and (not bus_filter or bus_filter.match(ln.bus1)) and (not line_filter or line_filter.match(ln.name)) and (not carrier_filter or carrier_filter.match(ln.carrier)):
                    if carrier_color:
                        if ln.carrier and ln.carrier not in carriers:
                            carriers[ln.carrier] = None
                    ln.selected = True
                if ln.selected or context:
                    components[bus].lines_count += 1
                    components[ln.bus1].lines_count += 1
                    key = "%s (bus)" % ln.bus1
                    if key not in visited:
                        queue.append((ln.bus1, neighbourhood - 1))   # add neighbouring (adjacent) bus to queue
