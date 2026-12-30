# Player display names

`PlayerKey` is preserved exactly as supplied by the match dataset and remains the join key.
`DisplayName` is the user-facing name used by player search, profiles, comparisons and charts.
The master file now contains expanded names for recognized entries. Where a name cannot be
expanded confidently, the original source label is retained rather than inventing a name.

To edit a label, update `data/dim_Player_Master.csv` in the `DisplayName` column only.
Do not change `PlayerKey`, because it is used to join awards to the player dimension.
