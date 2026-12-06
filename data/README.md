# Household turnout data

Each row in `households.csv` describes one Michigan household with two voters in the study file and an assignment to either the Self or Neighbors letter. All eligible households stay in the dataset regardless of how their members voted. Use `both_arms_in_block` to identify the households in the main regression.

| Column | Meaning |
|---|---|
| `household_id` | Household identifier from the replication file |
| `block_id` | Geographic randomization block from the replication file |
| `arm` | Assigned letter, `Self` or `Neighbors` |
| `votes_2006` | Number of the two study voters who voted in the August 2006 primary |
| `votes_2004` | Number of the two study voters who voted in the August 2004 primary, before the mailings |
| `both_voted_2006` | 1 if both voters voted in the August 2006 primary, 0 otherwise |
| `both_arms_in_block` | 1 if the block contains at least one eligible household assigned to each letter, 0 otherwise |

`sample_flow.json` gives the number of observations at each step and the SHA-256 checksum of the source file. `source_turnout.csv` gives the number of voters and the turnout rate as a fraction in each of the five original groups. The build checks these rates against Table 2 in the paper.

The build cell in `household_turnout.ipynb` downloads the public replication file, checks that the records for both voters agree on household size, assignment, and block, and adds their turnout indicators. The source archive is CC0 1.0. Cite the authors and archive when using these data. [Yale Dataverse replication archive](https://doi.org/10.60600/YU/CGMWNW) · [Individual-level source file](https://dataverse.yale.edu/file.xhtml?fileId=42238&version=2.0) · [Published study](https://doi.org/10.1017/S000305540808009X)
