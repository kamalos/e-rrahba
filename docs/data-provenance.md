# Data provenance (to state in the report and the video)

- The training price (`prix_dh`) is partly simulated: the cleaning script rewrites or blends every price with a
  rule-based formula (weight x DH/kg x breed, Eid-proximity, purchasing-power and sex factors), re-assigns the
  gender labels randomly to reach 80 % females and adjusts weights by rules. The model's metrics therefore
  describe how well it fits this calibrated dataset, not real market prices.
- The dataset has no legend for `race_code` and `region_code`. The names shown on the website are a team
  convention: the codes present in the CSV, in ascending order, receive the website's names in list order
  (breeds 0,1,2,4,6 -> Sardi, Timahdite, Beni Guil, D'man, Boujaad; regions 3,4,6,7,8,9,11 -> Tanger-Tétouan-Al Hoceïma,
  L'Oriental, Fès-Meknès, Rabat-Salé-Kénitra, Béni Mellal-Khénifra, Casablanca-Settat, Marrakech-Safi).
  The same note is stored in `metadata.code_mapping_note` of the exported model.
- Categories absent from the data ("Autre", the 5 other regions) are not supported: the API returns
  `422 unsupported_value` and the website does not offer them.
