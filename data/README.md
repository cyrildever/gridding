# Dataset creation

1) Download the CSV file from the [official French government website](https://adresse.data.gouv.fr/donnees-nationales).

It should be a file called `adresses-france.csv`.

2) Use it to build both the repository and dictionary files:
```console
$ cd <path/to/>gridding/packages/py/
$ python3 build_repo.py -f="<path/to/>adresses-france.csv"
```

3) Save and compress the two generated files:
```console
$ gzip -v -9 fr_address_dictionary.csv && mv fr_address_dictionary.csv.gz ../../data/
$ gzip -v -9 fr_address_repository.csv && mv fr_address_repository.csv.gz ../../data/
```


<hr />
&copy; 2024 Cyril Dever. All rights reserved.