# Did the Reasoning Behind the Luka Dončić Trade Hold Up?

## Setup
Requires PostgreSQL and Python 3.12. A Kaggle API token goes in `~/.kaggle/access_token`.

```
conda create -n luka python=3.12 -y && conda activate luka
pip install -r requirements.txt
createdb luka
for f in team team_details player common_player_info game game_summary inactive_players draft_history; do
  kaggle datasets download wyattowalsh/basketball -f csv/$f.csv -p data
done
python scripts/load_raw.py
```

Data: [NBA Database](https://www.kaggle.com/datasets/wyattowalsh/basketball) (wyattowalsh), loaded unchanged into the `raw` schema.
