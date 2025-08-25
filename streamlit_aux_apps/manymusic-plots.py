import json
import random
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st


sys.path.append("mtg-jamendo-dataset/scripts/")
import commons

data_dir = Path("data/")


aspects = ("arousal", "valence")
traject_types = ("ascending", "descending", "peaks", "climax")


example_size = 3


def audio_url(trackid):
    """Return the Jamendo URL for a given trackid."""
    return f"https://mp3d.jamendo.com/?trackid={trackid}&format=mp32#t=0,120"


def play(tid: str):
    """Play a track and print tags from its tid."""
    jamendo_url = audio_url(tid)
    track = tracks[tid]
    tags = [t.split("---")[1] for t in track["tags"]]

    st.write("---")
    st.write(f"**Track {tid}** - tags: {', '.join(tags)}")
    st.audio(jamendo_url, format="audio/mp3", start_time=0)


@st.cache_data
def load_data():
    """Load and prepare ground truth in the streamlit cache."""

    data_models = pd.read_csv(
        data_dir / "mtg-jamendo-predictions.tsv", sep="\t", index_col=0
    )
    data_av = pd.read_pickle(data_dir / "mtg-jamendo-predictions-av.pk")
    data_algos = pd.read_pickle(data_dir / "mtg-jamendo-predictions-algos.pk")

    data = pd.concat([data_models, data_av, data_algos], axis=1)
    data.index = pd.Index(map(lambda x: int(x.split("/")[1]), data.index))

    mtg_jamendo_file = "mtg-jamendo-dataset/data/autotagging.tsv"
    tracks, _, _ = commons.read_file(mtg_jamendo_file)
    return data, tracks


data, tracks = load_data()
tids_clean = set(tracks.keys())


# read first column of preselction.tsv
preselection_data = pd.read_csv("data/preselection.tsv.2", sep="\t", index_col=0)
tids_clean = preselection_data.index.tolist()

print(f"Kept {len(tids_clean)} samples")

data_styles = data.filter(like="genre_discogs400-discogs-effnet-1")

data_genres = data_styles.groupby(lambda x: x.split("---")[1], axis=1).max()

genres_blacklist = ["Non-Music", "Stage & Screen", "Children's"]
data_genres = data_genres.drop(columns=genres_blacklist)

data_genres_mtg_jamendo = data_genres.copy()
data_genres = data_genres[data_genres.index.isin(tids_clean)].copy()

# drop genres blacklists:
data_genres_sum = (data_genres > 0.1).sum()
data_genres_mtg_jamendo_sum = (data_genres_mtg_jamendo > 0.1).sum()

data_genres_percent = 100 * data_genres_sum / data_genres_mtg_jamendo_sum

# combine both series in a dataframe with an identifier column
# df = pd.concat([data_genres_sum, data_genres_mtg_jamendo_sum])
# df = pd.DataFrame(df)
# df["Subset"] = ["Filtered"] * len(data_genres_sum) + ["All"] * len(
#     data_genres_mtg_jamendo_sum
# )
df = pd.DataFrame(data_genres_sum)

# make a barplot x_label = genre, y_label = count, hue = subset, add grids
fig, ax = plt.subplots()
ax.grid(axis="both")
ax = sns.barplot(
    x=df.index,
    y=df[0],
    # hue=df["Subset"],
)
ax.set_ylabel("Number of tracks")
ax.set_xlabel("Genre")

# rotate x labels
for item in ax.get_xticklabels():
    item.set_rotation(90)
    # rename item
labels = data_genres_percent.values.tolist()
labels = [f"{data_genres_sum.index[i]} ({x:.1f}%)" for i, x in enumerate(labels)]
ax.set_xticklabels(labels)

st.pyplot(fig)

data_voice = data["voice_instrumental-discogs-effnet-1---voice"] > 0.4

data_voice_couts = data_voice.sum()
data_voice_couts_filtered = data_voice[data_voice.index.isin(tids_clean)].sum()


# percentage of voice tracks in the dataset
perc_voice = 100 * data_voice_couts / len(data)
perc_voice_filtered = 100 * data_voice_couts_filtered / len(tids_clean)

st.write(
    f"""
## Voice tracks
{perc_voice:.2f}% of tracks in the dataset are voice tracks.
{perc_voice_filtered:.2f}% of tracks in the filtered dataset are voice tracks.
"""
)
