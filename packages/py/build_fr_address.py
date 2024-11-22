import argparse
import csv
import re
from contextlib import nullcontext
from datetime import datetime

from gridding import GPS, Grid, hash, METER, Normalizer, Resolution, string2bytearray


def process(args):
    """
    Build the different source files for the app

    Arguments
    ---------
    -r --repository
        add flag to get the repository file
    -d --dictionary
        add flag to get the dictionary file
    -g --grid
        add flag to get the resulting grid file

    Usage
    -----
    $ python3 build_fr_address.py -f "../../data/adresses-france.csv" -r -d -g

    Beforehand, for France, download into the ./data/ folder the latest CSV file coming from https://adresse.data.gouv.fr/donnees-nationales
    _(it's a 26,048,452 lines file as of November 10th, 2024)_

    **IMPORTANT**: Use the `-g` operator with caution as it's heavily time- and resources-consuming (less than 150Hz).

    @see https://github.com/BaseAdresseNationale/adresse.data.gouv.fr/blob/master/public/schemas/adresses-csv.md
    """
    nb = 0
    normalizer = Normalizer()

    if args.grid:
        grid = Grid(resolution=Resolution(size=200, unit=METER))

    with open(args.file, "r") as input, (
        open("fr_address_repository.csv", "w") if args.repository else nullcontext()
    ) as repo, (
        open("fr_address_dictionary.csv", "w") if args.dictionary else nullcontext()
    ) as dico, (
        open("fr_address_grid.csv", "w") if args.grid else nullcontext()
    ) as carreaux:
        print(
            str.format(
                "{} - Start building:{}{}{}",
                datetime.now().isoformat(),
                "\n\t- repository" if args.repository else "",
                "\n\t- dictionary" if args.dictionary else "",
                "\n\t- grid" if args.grid else "",
            )
        )
        input_reader = csv.reader(input, delimiter=";")
        for parts in input_reader:
            try:
                if parts[0] != "id" and len(parts) > 13:
                    numero = parts[2]
                    rep = parts[3]
                    voie = parts[4]
                    city = (
                        parts[17] if "arrondissement" in parts[7].lower() else parts[7]
                    )
                    cp = parts[5] if parts[5] else parts[6]
                    postal_code = cp.lower().replace("2a", "20").replace("2b", "20")
                    if postal_code:
                        # numero rep nom_voie code_postal|code_insee nom_commune|libelle_acheminement
                        full_address = re.sub(
                            r"\s+", " ", f"{numero} {rep} {voie} {postal_code} {city}"
                        ).strip()
                        normalized = normalizer.normalize(full_address)
                        if normalized and parts[12] and parts[13]:
                            hashed = hash(string2bytearray(normalized)).hex()
                            gps = GPS(float(parts[12]), float(parts[13]))
                            if repo:
                                repo.write(f"{hashed},{gps.y()},{gps.x()}\n")
                            if dico:
                                dico.write(
                                    f"{hashed},{full_address.replace(',', '')}\n"
                                )
                            if carreaux:
                                carreau, tile = grid.from_gps(gps)
                                carreaux.write(
                                    f"{hashed},{carreau},{tile.to_string()}\n"
                                )
                            nb += 1
                            if nb % 10000 == 0:
                                print(
                                    f"{datetime.now().isoformat()} - 10000 new lines written, {nb} already processed. Keep working..."
                                )
            except Exception as e:
                print(
                    f"{datetime.now().isoformat()} - An error occurred with the following line: {';'.join(parts)}"
                )
                print(e)
                continue

    print(f"{datetime.now().isoformat()} - Job terminated: {nb} lines written.")


if __name__ == "__main__":
    arg_parser = argparse.ArgumentParser()
    arg_parser.add_argument(
        "-f", "--file", help="The source CSV file to use", required=True
    )
    arg_parser.add_argument(
        "-r",
        "--repository",
        action=argparse.BooleanOptionalAction,
        help="Add to generate repository",
    )
    arg_parser.add_argument(
        "-d",
        "--dictionary",
        action=argparse.BooleanOptionalAction,
        help="Add to generate dictionary",
    )
    arg_parser.add_argument(
        "-g",
        "--grid",
        action=argparse.BooleanOptionalAction,
        help="Add to generate address grid / 'carreaux'",
    )
    args = arg_parser.parse_args()

    if not args.file:
        raise Exception("Missing mandatory file path")

    process(args)
