import sys
import argparse
import pypsa
from .config import *
from .config import __project__, __version__
from .core import generate


def main():

    # parse arguments passed to PyPSATopo
    parser = argparse.ArgumentParser()
    parser.add_argument("--focus", nargs = "+", help = "Focus on one or more buses to start visiting")
    parser.add_argument("--neighbourhood", nargs = "+", type = int, help = "Specify how much neighbourhood (around the bus to focus on) should be visited")
    parser.add_argument("--bus-filter", action = "store", help = "Include/exclude buses in/from the topographical representation of the network in function of a regular expression")
    parser.add_argument("--generator-filter", action = "store", help = "Include/exclude generators in/from the topographical representation of the network in function of a regular expression")
    parser.add_argument("--load-filter", action = "store", help = "Include/exclude loads in/from the topographical representation of the network in function of a regular expression")
    parser.add_argument("--store-filter", action = "store", help = "Include/exclude stores in/from the topographical representation of the network in function of a regular expression")
    parser.add_argument("--storage-unit-filter", action = "store", help = "Include/exclude storage units in/from the topographical representation of the network in function of a regular expression")
    parser.add_argument("--link-filter", action = "store", help = "Include/exclude links in/from the topographical representation of the network in function of a regular expression")
    parser.add_argument("--line-filter", action = "store", help = "Include/exclude lines in /from the topographical representation of the network in function of a regular expression")
    parser.add_argument("--carrier-filter", action = "store", help = "Include/exclude components based on their carriers in /from the topographical representation of the network in function of a regular expression")
    parser.add_argument("--no-negative-efficiency", action = "store_true", help = "Invert the sense of the arrow (i.e. to point to bus0 instead) when dealing with links with negative efficiencies")
    parser.add_argument("--broken-missing", action = "store_true", help = "Include broken links and missing buses in the topographical representation of the network")
    parser.add_argument("--carrier-color", nargs = "*", help = "Specify a palette to color components in function of their carriers")
    parser.add_argument("--context", action = "store_true", help = "Show selected components in the topographical representation of the network amongst excluded components")
    parser.add_argument("--file-output", nargs = "+", help = "Specify the file name where to save the topographical representation of the network")
    parser.add_argument("--file-format", choices = ["svg", "png", "jpg", "gif", "pdf", "ps"], help = "Specify the file format that the topographical representation of the network is saved as")
    parser.add_argument("--log", action = "store_true", help = "Show all log messages while generating the topographical representation of the network")
    parser.add_argument("--log-info", action = "store_true", help = "Show only info log messages while generating the topographical representation of the network")
    parser.add_argument("--log-warning", action = "store_true", help = "Show only warning log messages while generating the topographical representation of the network")
    args, files = parser.parse_known_args()


    # process arguments
    if args.neighbourhood is None:
        neighbourhood = 0
    else:
        neighbourhood = args.neighbourhood[0] if len(args.neighbourhood) == 1 else args.neighbourhood
    bus_filter = args.bus_filter if args.bus_filter else None
    generator_filter = args.generator_filter if args.generator_filter else None
    load_filter = args.load_filter if args.load_filter else None
    store_filter = args.store_filter if args.store_filter else None
    storage_unit_filter = args.storage_unit_filter if args.storage_unit_filter else None
    link_filter = args.link_filter if args.link_filter else None
    line_filter = args.line_filter if args.line_filter else None
    carrier_filter = args.carrier_filter if args.carrier_filter else None
    carrier_color = args.carrier_color if args.carrier_color else None
    if args.carrier_color is None:
        carrier_color = None
    else:
        length = len(args.carrier_color)
        if length == 0:
            carrier_color = True
        elif length % 2 != 0:
            logger.error("The number of arguments specified for argument 'carrier_color' is not even (each specified carrier should have a color associated to it)!")
            sys.exit(-1)   # set exit code to unsuccessful and exit
        else:
            carrier_color = dict()
            for i in range(0, len(args.carrier_color), 2):
                carrier_color[args.carrier_color[i]] = args.carrier_color[i + 1]
    file_format = args.file_format if args.file_format else FILE_FORMAT


    # display PyPSATopo information
    if args.log or args.log_info:
        logger.info("%s version %s" % (__project__, __version__))


    if files:

        # loop through files passed as arguments
        for i in range(len(files)):

            # generate output file name
            file_output = args.file_output[i] if args.file_output and i < len(args.file_output) else "%s.%s" % (files[i].rsplit(".", 1)[0], file_format)


            # generate topographical representation of network
            status = generate(files[i], focus = args.focus, neighbourhood = neighbourhood, bus_filter = bus_filter, generator_filter = generator_filter, load_filter = load_filter, store_filter = store_filter, storage_unit_filter = storage_unit_filter, link_filter = link_filter, line_filter = line_filter, carrier_filter = carrier_filter, negative_efficiency = not args.no_negative_efficiency, broken_missing = args.broken_missing, carrier_color = carrier_color, context = args.context, file_output = file_output, file_format = file_format, log = args.log, log_info = args.log_info, log_warning = args.log_warning)


            # check status of generation
            if status:
                sys.exit(status)   # set exit code with returned status and exit

    else:

        # process arguments
        file_output = args.file_output[0] if args.file_output else FILE_OUTPUT


        # create dummy (PyPSA) network
        network = pypsa.Network(name = "My Dummy Network")


        # add some dummy components to dummy network
        network.add("Bus", "electricity")
        network.add("Bus", "hydrogen")
        network.add("Generator", "wind", bus = "electricity")
        network.add("Generator", "solar", bus = "electricity")
        network.add("Load", "transport", bus = "electricity")
        network.add("Load", "industry", bus = "hydrogen")
        network.add("Store", "battery", bus = "electricity")
        network.add("StorageUnit", "hydro", bus = "electricity")
        network.add("Link", "electrolysis", bus0 = "electricity", bus1 = "hydrogen")


        # generate topographical representation of dummy network
        status = generate(network, focus = args.focus, neighbourhood = neighbourhood, bus_filter = bus_filter, generator_filter = generator_filter, load_filter = load_filter, store_filter = store_filter, storage_unit_filter = storage_unit_filter, link_filter = link_filter, line_filter = line_filter, carrier_filter = carrier_filter, negative_efficiency = not args.no_negative_efficiency, broken_missing = args.broken_missing, carrier_color = carrier_color, context = args.context, file_output = file_output, file_format = file_format, log = args.log, log_info = args.log_info, log_warning = args.log_warning)


    # set exit code and finish
    sys.exit(status)


if __name__ == "__main__":
    main()
