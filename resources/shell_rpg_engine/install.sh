#!/bin/bash

ENGINE=$(basename -s .py $1)

rm -fr /tmp/bin
mkdir /tmp/bin
mkdir /tmp/bin/quests
cp quests/npc_def.py /tmp/bin/quests
cp $ENGINE.py /tmp/bin
for i in $(python3 -c "import $ENGINE; print(*$ENGINE.ACTIONS.keys())"); do
    bin=/tmp/bin/$i
    unlink $bin 2>/dev/null
    ln -s $ENGINE.py $bin
    chmod +x $bin
done

export PATH=/tmp/bin:$PATH

rm /tmp/player.json 2>/dev/null


# Reset the map

rm -rf /tmp/game_map
python3 quests/npc_def.py


# Set initial player state
cat > /tmp/player.json << EOF
{
    "name": "Player",
    "level": 1,
    "base_dir": "/tmp/game_map",
    "quests": [],
    "quests_done": [],
    "commands": [
        {"type": "command", "value": "talk", "desc": "Talk to an NPC"},
        {"type": "command", "value": "player", "desc": "Show player information"},
        {"type": "command", "value": "cd <directory>", "desc": "Change directory"},
        {"type": "command", "value": "cd ..", "desc": "Go up one directory"},
        {"type": "command", "value": "ls", "desc": "List files in the current directory"}
    ]
}
EOF

# Print initial message
cat << EOF
Welcome to the game!

=========================

You wake up in the middle of a road, with no memory of how you got there.
In fact you've lost almost all your memory.
The only thing you remember is:
- to walk: cd <somewhere>
- to walk back to the previous location: cd ..
- to look around: ls
- to talk: talk <npc>

EOF

cd /tmp/game_map
export PS1='$>'
bash --norc
