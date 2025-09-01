import os
import json
import shutil
import pwd
import hashlib

base = "/tmp/game_map"

class QuestValidation:
    def __init__(self, quest, player, npc):
        self.player = player
        self.quest = quest
        self.npc = npc

    def pre_quest(self):
        pass

    def validate_quest(self):
        pass

    def post_quest(self):
        pass

class Checks:
    @staticmethod
    def get_subdir_count(path):
        return len([d for d in os.listdir(path) if os.path.isdir(os.path.join(path, d))])
    
    @staticmethod
    def input_str(prompt):
        return input(prompt).strip()
    
    @staticmethod
    def file_under_location(file_name, location):
        for root, dirs, files in os.walk(f"{base}/{location}"):
            if file_name in files:
                return True
        return False
    
    @staticmethod
    def file_hash_match(file_path, expected_hash):
        if not os.path.exists(file_path):
            return False
        with open(file_path, 'rb') as f:
            content = f.read()
            return hashlib.sha256(content).hexdigest() == expected_hash
        

    @staticmethod
    def file_content_match(file_path, expected_content):
        if not os.path.exists(file_path):
            return False
        with open(file_path, 'r') as f:
            content = f.read().strip()
            return content == expected_content
        
    @staticmethod
    def has_duplicate_in_dir(original_file, target_dir):
        original_hash = hashlib.sha256(open(original_file, 'rb').read()).hexdigest()
        for root, dirs, files in os.walk(target_dir):
            for file in files:
                if file == os.path.basename(original_file):
                    continue
                file_path = os.path.join(root, file)
                if hashlib.sha256(open(file_path, 'rb').read()).hexdigest() == original_hash:
                    return True
        return False
    
    @staticmethod
    def file_is_a_symlink_to(file_path, target_path):
        if not os.path.islink(file_path):
            return False
        return os.readlink(file_path) == target_path 

class Mkdir(QuestValidation): # Quest giver: Toto, Location: village

    def validate_quest(self):
        if Checks.get_subdir_count(f"{base}/village") >= 3:
            return True, "Great job! You have created 3 houses in the village."
        else:
            return False, "You need to create 3 houses in the village using the mkdir command."
        

class ReadFile(QuestValidation): # Quest giver: Toto, Location: forest

    def validate_quest(self):
        if Checks.input_str("Please read the sign for me: ") == "cd ../village":
            return True, "Thank you for reading the sign!"
        else:
            return False, "That's not what the sign says! Please try again."
    
class WhoIsThere(QuestValidation): # Quest giver: Titi, Location: village

    def validate_quest(self):
        if Checks.input_str("Please give me your name: ") == pwd.getpwuid(os.getuid()).pw_name:
            with open(f"{base}/village/tools.obj", 'w') as f:
                f.write("c047eaea91e27374")
            return True, "Thank you for giving your name!"
        else:
            return False, "That's not your name! Please try again."
        
class Move(QuestValidation): # Quest giver: Tata, Location: mountain

    def validate_quest(self):
        if Checks.file_under_location("tata.npc", "village") and not Checks.file_under_location("tata.npc", "mountain"):
            return True, "Home sweet home!"
        else:
            return False, "Please help me move to the village."
        
class Fedex1(QuestValidation): # Quest giver: Worker, Location: .secret_passage

    def validate_quest(self):
        if Checks.file_content_match(f"{base}/mountain/.secret_passage/tools.obj", "c047eaea91e27374"):
            os.rename(f"{base}/mountain/.secret_passage", f"{base}/mountain/tunnel")
            os.chmod(f"{base}/mountain/tunnel/mountainroad", 0o755)
            return True, "Thank you for bringing the tools!"
        else:
            return False, "You need to bring the tools from the village to the hidden passage."


class Copy(QuestValidation): # Quest giver: Merchant, Location: mountainroad

    def validate_quest(self):
        if Checks.has_duplicate_in_dir(f"{base}/mountain/tunnel/mountainroad/wheel.obj", f"{base}/mountain/tunnel/mountainroad"):
            return True, "Great job! You have copied the good wheel."
        else:
            return False, "You need to copy the content of the good wheel."
        
class SortBooks(QuestValidation): # Quest giver: Servant, Location: castle

    def validate_quest(self):
        library_path = f"{base}/mountain/tunnel/mountainroad/valley/castle/library"
        for file in os.listdir(library_path):
            if file.endswith(".obj"):
                if Checks.file_content_match(f"{library_path}/{file}", "A\nB\nC\nZ\n"):
                    return True, "Thank you for sorting the books!"
        return False, "You need to sort the books in the library."
        
class Shortcut(QuestValidation): # Quest giver: Guard, Location: dungeon

    def validate_quest(self):
        dungeon_path = f"{base}/mountain/tunnel/mountainroad/valley/castle/dungeon"
        if Checks.file_is_a_symlink_to(f"{dungeon_path}/shortcut", f"{base}/village/"):
            return True, "You have created a shortcut to the village!"
        else:
            return False, "You need to create a shortcut to the village."

class HiddenFile(QuestValidation): # Quest giver: Toto, Location: forest

    def validate_quest(self):
        if Checks.input_str("What is the content of the hidden passage map ?") == "cd ../mountain/.secret_passage":
            self.post_quest()
            return True, "You have found the hidden passage map!"
        else:
            return False, "You need to find the hidden passage map in the forest."
        
    def post_quest(self):
        os.chmod(f"{base}/mountain/.secret_passage", 0o755)
        os.chmod(f"{base}/mountain/.secret_passage/mountainroad", 0o600)


class AcceptShell(QuestValidation): # Quest giver: Fisherman, Location: sea
    def validate_quest(self):
        if Checks.input_str("Do you want the nice shell ? (yes/no) ") == "yes":
            return True, "Thank you for accepting the nice shell!"
        else:
            return False, "OK, ask me again if you want it."
    
    def post_quest(self):
        os.system('export PS1="\\u@\\h \\w> "; exec bash --norc')
        
class AlwaysValid(QuestValidation): # For any quest that is always valid: For example, to give something to the player or print some lore related messages and progress in the story.

    def validate_quest(self):
        return True, ""
    
class Story1(AlwaysValid): # Quest giver: Toto, Location: village

    # Toto says this after completing the mkdir quest.
    def post_quest(self):
        print("You seems quite tallented.")
        print("You should look around in the forest and the mountain, there are some villagers who might need your help.")

class Story2(AlwaysValid): # Quest giver: Tata, Location: mountain

    # Tata says this after completing the move quest.
    def post_quest(self):
        print("Thank you for helping me move to the village.")
        print("I wanted to go to the other side of the mountain, but I broke my leg doing so.")
        print("It was really easy to go to the other side of the mountain a few weeks ago, but the shortcut was destroyed with the village.")


class Story3(AlwaysValid): # Quest giver: Worker, Location: .secret_passage
    # Worker says this after completing the fedex1 quest.
    def post_quest(self):
        print("Thank you for bringing the tools!")
        print("I can now make a tunnel through the mountain to the village.")
        print("Since the shortcut was destroyed, it's really hard to go to the castle, many villagers take risks to go through the mountain.")

class Story4(AlwaysValid): # Quest giver: Merchant, Location: mountainroad

    # Merchant says this after completing the copy quest.
    def post_quest(self):
        print("Thank you for copying the good wheel!")
        print("You helped to build the tunnel through the mountain ? That's great! You should go to the castle, the King might be looking for someone like you.")


MAP =  {
     "subzones": [
        {
            "name": "village",
            "npcs":
            [
                {
                    "name": "Toto",
                    "talk": "Bonjour",
                    "quests":
                    [
                        {
                            "name": "mkdir",
                            "must_done": [],
                            "text": "The village is in ruins, we need to rebuild it. Can you help me? Use the mkdir command to create 3 directories (houses) in the village.",
                            "desc": "Help rebuild the village. Make 3 houses in the village.",
                            "level": 1,
                            "script": "quests.npc_def.Mkdir",
                            "rewards": [
                                {
                                    "type": "command",
                                    "name": "cat <file>",
                                    "desc": "Read the content of a file",
                                },
                            ]
                        },
                        {
                            "name": "story1",
                            "must_done": ["mkdir"],
                            "script": "quests.npc_def.Story1",
                            "desc": "Toto tells you that you should look around in the forest and the mountain, there are some villagers who might need your help.",
                            "level": 0,
                            "rewards": [],
                        }
                    ]
                },
                {
                    "name": "Titi",
                    "talk": "Bonjour",
                    "quests":
                    [
                        {
                            "name": "who_s_there",
                            "must_doing": ["fedex1"],
                            "text": "You want tools to create a tunnel through the mountain? Of course, but first you need to give me your name.",
                            "desc": "Give your name to Titi.",
                            "level": 1,
                            "script": "quests.npc_def.WhoIsThere",
                            "rewards": []
                        },
                    ]
                }
            ]
        },
        {
            "name": "mountain",
            "npcs":
            [
                {
                    "name": "Tata",
                    "talk": "Bonjour",
                    "quests":
                    [
                        {
                            "name": "move",
                            "must_done": [],
                            "text": "I have a broken leg. Please help me move to the village.",
                            "desc": "Help Tata move to the village.",
                            "level": 1,
                            "script": "quests.npc_def.Move",
                            "rewards":
                            [
                                {
                                    "type": "command",
                                    "name": "ls -a",
                                    "desc": "List all files in the current directory, including hidden files",
                                },
                            ]
                        },
                        {
                            "name": "story2",
                            "must_done": ["move"],
                            "script": "quests.npc_def.Story2",
                            "desc": "Tata tells you that there once was a shortcut through the mountain, but it was destroyed with the village.",
                            "level": 0,
                            "rewards": []
                        }
                    ]
                }
            ],
            "subzones": [
                {
                    "name": ".secret_passage",
                    "must_done": ["list_hidden"],
                    "post_creation": lambda _: os.chmod(_, 0o600), # Must finishing the list_hidden quest to access this zone.
                    "npcs":
                    [
                        {
                            "name": "Worker",
                            "talk": "Hello",
                            "quests":
                            [
                                {
                                    "name": "fedex1",
                                    "must_done": [],
                                    "text": "I want you to go to the village and bring me tools to make a tunnel through the mountain, ask the villager named titi.npc.",
                                    "desc": "Bring tools from the village to the hidden passage.",
                                    "level": 2,
                                    "script": "quests.npc_def.Fedex1",
                                    "setup_quest": "quests.npc_def.SetupFedex1"
                                },
                                {
                                    "name": "story3",
                                    "must_done": ["fedex1"],
                                    "script": "quests.npc_def.Story3",
                                    "desc": "Worker tells you that a new tunnel is available to go to the other side of the mountain.",
                                    "level": 0,
                                    "rewards": []
                                }
                            ]
                        }
                    ],
                    "subzones":
                    [
                        {
                            "name": "mountainroad",
                            "post_creation": lambda _: os.chmod(_, 0o600), # Must finishing the fedex1 quest to access this zone. // FIXME: Permissions are reset after fedex1 quest 
                            "npcs":
                            [
                                {
                                    "name": "Merchant",
                                    "talk": "Hello, I'm a traveling merchant.",
                                    "quests":
                                    [
                                        {
                                            "name": "copy",
                                            "must_done": [],
                                            "text": "One of my carriage wheels is broken, the other one is fine. Can you make a copy of the good wheel?",
                                            "desc": "Help the merchant by copying the content of the good wheel.",
                                            "level": 2,
                                            "script": "quests.npc_def.Copy",
                                        },
                                        {
                                            "name": "story4",
                                            "must_done": ["copy"],
                                            "script": "quests.npc_def.Story4",
                                            "desc": "Merchant tells you that you should go to the castle, the King might be looking for someone like you.",
                                            "level": 0,
                                            "rewards": []
                                        }
                                    ]
                                }
                            ],
                            "objects":
                            [
                                {
                                    "name": "wheel",
                                    "desc": "A perfectly working wheel from a merchant's carriage.",
                                    "content": "a312cb11576b058d0b9a13e1c06c61ac"
                                }
                            ],
                            "subzones":
                            [
                                {
                                    "name": "lake",
                                    "subzones": [
                                        {
                                            "name": "sea",
                                            "symlink_to": "forest/sea",
                                        }
                                    ],
                                },

                                {
                                    "name": "valley",
                                    "npcs": [],
                                    "objects": [],
                                    "subzones":
                                    [
                                        {
                                            "name": "castle",
                                            "npcs": [
                                                {
                                                    "name": "Servant",
                                                    "talk": "Welcome to the castle.",
                                                    "quests": [
                                                        {
                                                            "name": "sort_books",
                                                            "must_done": [],
                                                            "text": "Sorry but I can't guide you through the castle, I have to sort the books in the library.",
                                                            "desc": "Sort the books in the castle library.",
                                                            "level": 2,
                                                            "script": "quests.npc_def.SortBooks"
                                                        }
                                                    ]
                                                }
                                            ],
                                            "subzones": [
                                                {
                                                    "name": "library",
                                                    "objects": [
                                                        {
                                                            "name": "book",
                                                            "desc": "A book that needs to be sorted.",
                                                            "content": "Z\nB\nA\nC\n"
                                                        }
                                                    ],
                                                },
                                                {
                                                    "name": "dungeon",
                                                    "npcs": [
                                                        {
                                                            "name": "Guard",
                                                            "talk": "...",
                                                            "quests": [
                                                                {
                                                                    "name": "shortcut",
                                                                    "must_done": ["sort_books"],
                                                                    "text": "I need a shortcut to the village, can you create one?",
                                                                    "desc": "Create a shortcut to the village.",
                                                                    "level": 3,
                                                                    "script": "quests.npc_def.shortcut"
                                                                }
                                                            ]
                                                        }
                                                    ]
                                                },
                                                {
                                                    "name": "throne_room",
                                                }
                                            ]
                                        }
                                    ]
                                }
                            ]
                        },
                    ]
                }
            ],
        },
        {
            "name": "forest",
            "npcs":
            [
                {
                    "name": "Toto",
                    "talk": "Bonjour",
                    "quests":
                    [
                        {
                            "must_done": [],
                            "name": "list_read",
                            "text": "I've lost my glasses, please read the sign for me so I can go back to the village.",
                            "desc": "Read the sign in the forest.",
                            "level": 1,
                            "script": "quests.npc_def.ReadFile",
                            "rewards":
                            [
                                {
                                    "type": "command",
                                    "name": "mv <source> <destination>",
                                    "desc": "Move a file from source to destination",
                                },
                            ]
                        },
                        {
                            "must_done": ["list_read"],
                            "name": "list_hidden",
                            "text": "There is a treasure map hidden in the forest",
                            "desc": "Find and read the hidden sign in the forest.",
                            "level": 2,
                            "script": "quests.npc_def.HiddenFile"
                        }
                    ]
                },
            ],
            "objects":
            [
                {
                    "name": "sign",
                    "desc": "A wooden sign with some text on it.",
                    "content": "cd ../village\n"
                },
                {
                    "name": ".hidden_sign",
                    "desc": "A hidden map with some text on it.",
                    "content": "cd ../mountain/.secret_passage\n"
                }
            ],
            "subzones": [
                {
                    "name": "sea",
                    "npcs": [
                        {
                            "name": "Fisherman",
                            "talk": "Hello, I'm fishing here. There are many shells on the beach.",
                            "quests": [
                                {
                                    "name": "collect_shells",
                                    "must_done": [],
                                    "text": "I've found a nice shell but I have no use for it. I can give it to you if you want.",
                                    "desc": "Get the nice shell from the fisherman.",
                                    "level": 1,
                                    "script": "quests.npc_def.AcceptShell",
                                    "rewards": []
                                }
                            ]
                        }
                    ],
                }
            ]
            }
    ],
}

symlinks = []
post_ops = []
total_quests = 0
def create_zone(name, map_data):
    global symlinks
    global post_ops
    global total_quests
    for npcs in map_data.get("npcs", []):
        print(f"Creating NPC: {npcs['name']} in {name}")
        npc_path = os.path.join(name, f"{npcs['name'].lower()}.npc")
        total_quests += len(npcs.get("quests", [])) 
        with open(npc_path, 'w') as npc_file:
            json.dump(npcs, npc_file, indent=4)
        print(f"Created NPC file at {npc_path}")
    for obj in map_data.get("objects", []):
        print(f"Creating object: {obj['name']} in {name}")
        obj_path = os.path.join(name, f"{obj['name'].lower()}.obj")
        with open(obj_path, 'w') as obj_file:
            obj_file.write(obj['content'])
        print(f"Created object file at {obj_path}")
    for subzone in map_data.get("subzones", []):
        if subzone.get("name", None) is None:
            continue
        print(f"Creating subzone: {subzone['name']} in {name}")
        subzone_path = os.path.join(name, subzone['name'])
        symlink = subzone.get("symlink_to", None)
        if symlink:
            symlinks.append((subzone_path, symlink))
        else:
            print(f"Creating directory for subzone {subzone['name']}")
            os.makedirs(subzone_path, exist_ok=True)
            post_creation = subzone.get("post_creation", None)
            if (post_creation):
                post_ops.append((post_creation, subzone_path))
            create_zone(subzone_path, subzone)


def create_symlinks(base_dir):
    for link, target in symlinks:
        link_path = os.path.join(base_dir, link)
        target_path = os.path.join(base_dir, target)
        if not os.path.exists(target_path):
            print(f"Target {target_path} does not exist for symlink {link_path}, skipping.")
            continue
        try:
            os.symlink(target_path, link_path)
            print(f"Created symlink: {link_path} -> {target_path}")
        except FileExistsError:
            print(f"Symlink {link_path} already exists, skipping.")
        except Exception as e:
            print(f"Error creating symlink {link_path}: {e}")

def execute_post_ops():
    for func, arg in post_ops:
        try:
            func(arg)
            print(f"Executed post operation {func} on {arg}")
        except Exception as e:
            print(f"Error executing post operation on {arg}: {e}")

def dump_map(json_data):
    with open("game_map.json", 'w') as f:
        json.dump(json_data, f, indent=4)
    print("Game map dumped to game_map.json")


if __name__ == "__main__":
    #dump_map(MAP)
    base_dir = os.path.join("/tmp", "game_map")
    os.system(f"rm -rf {base_dir}")  # temp. cleanup
    os.makedirs(base_dir)
    create_zone(base_dir, MAP)
    create_symlinks(base_dir)
    execute_post_ops()
    print(f"Game map created at {base_dir} with total quests: {total_quests}")

### REST OF THE LORE IDEA:

"""
Speak to the King, he seems very young but he seems to recognize you.

You ask him about the village destruction, he tells you that the village was destroyed by brigands who arrived by the sea a few weeks ago.

That night the King lost his father, the previous King who went to defend the village with his army and an inexperienced mage.

The mage knew some powerful spells but was not able to control them, he accidentally destroyed the village and killed the previous King and his army.

As you can also cast some spells, the King asks you to be his new mage and help him defend the continent against the brigands.

You get a quest to find the mage's spellbook, which is hidden in the depth of the lake.

You eventually find a chest in the lake containing the spellbook, but it is protected by a spell requiring you to solve a riddle:
- "The content of the chest will be available to people who are in the tux group."
- "The content of the chest will be available to people who can cast the decryption spell: gpg -a --decrypt --cipher-algo AES256 <file>"

Being tux also allows you to enter the mage's quarters in the castle, where you can train your magic skills and learn new spells.

You eventually solve the riddle and decrypt the spellbook, which contains powerful spells to help you defend the continent:
One day the King asks you to help him with the brigands, they are back (comming from the sea) and they are stronger than ever.
- rm <file>: to remove files -> Used to delete enemies files, but enemies will come back. (neutral ending)
  - Improved rm command: rm * -> to remove all files in the current directory including the new King (bad ending)
- chmod <permissions> <file>: to change file permissions -> Used to make a script executable, the script does a rm -rf /* on the continent (worst ending)
  - Improved script: edit the script to change the rm -rf / to a safer command like rm *.enemy (good ending)
- ps -ef and kill <pid>: to manage processes -> Used to find the enemy spawning process and kill it (best ending)
"""