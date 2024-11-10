import argparse

from gridding import GPS, hash, Normalizer, string2bytearray

# Usage:
#   $ python3 build_repo.py -f"../../adresses-france.csv"
#
# Beforehand, for France, download into the ./data/ folder the latest CSV file coming from https://adresse.data.gouv.fr/donnees-nationales
# It's a 26,048,452 lines file as of November 2024.
#
# @see https://github.com/BaseAdresseNationale/adresse.data.gouv.fr/blob/master/public/schemas/adresses-csv.md


if __name__ == "__main__":
    arg_parser = argparse.ArgumentParser()
    arg_parser.add_argument("-f", "--file", help="The source CSV file to use")
    args = arg_parser.parse_args()

    if not args.file:
        raise Exception("Missing mandatory file path")

    nb = 0
    normalizer = Normalizer()

    with open(args.file, "r") as input, open(
        "fr_address_repository.csv", "w"
    ) as output, open("fr_address_dictionary.csv", "w") as dic:
        for line in input:
            parts = str(line).split(";")
            if parts[0] != "id" and len(parts) > 13:
                city = parts[17] if "arrondissement" in parts[7].lower() else parts[7]
                full_address = f"{parts[2]} {parts[3]} {parts[4]} {parts[5]} {city}"
                normalized = normalizer.normalize(full_address)
                if normalized and parts[12] and parts[13]:
                    hashed = hash(string2bytearray(normalized)).hex()
                    gps = GPS(float(parts[12]), float(parts[13]))
                    output.write(f"{hashed},{gps.y()},{gps.x()}\n")
                    dic.write(f"{hashed},{full_address}\n")
                    nb += 1
                    if nb % 100000 == 0:
                        print(f"100,000 new lines written. Keep working...")

    print(f"Job terminated: {nb} lines written.")
