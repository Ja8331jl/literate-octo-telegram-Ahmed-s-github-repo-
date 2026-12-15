"""Iron Gauntlet, a screen-reader-friendly terminal battle game."""

import os
import subprocess


def speak(text, interrupt=True):
	"""Speak game text via Speech Dispatcher without blocking the UI."""
	cmd = ["spd-say"]
	if interrupt:
		cmd.append("-C")
		subprocess.run(cmd, check=False)
		cmd = ["spd-say"]
	cmd.append(text)
	subprocess.Popen(cmd)


def play_sfx(sound_path):
	"""Play a local .wav or .ogg sound effect asynchronously via PipeWire."""
	if os.path.exists(sound_path):
		subprocess.Popen(["pw-play", sound_path])


CLASSES = {
	"Warrior": {
		"hp": 125, "energy": 8, "resource": "stamina",
		"abilities": [
			("Cleave", 0, 0, "attack", 17),
			("Power strike", 3, 1, "attack", 30),
			("Second wind", 4, 2, "heal", 24),
		],
	},
	"Mage": {
		"hp": 90, "energy": 13, "resource": "mana",
		"abilities": [
			("Arcane bolt", 0, 0, "attack", 20),
			("Fireball", 4, 1, "attack", 35),
			("Aether ward", 3, 2, "guard", 0),
		],
	},
	"Rogue": {
		"hp": 102, "energy": 10, "resource": "energy",
		"abilities": [
			("Quick cut", 0, 0, "attack", 16),
			("Backstab", 3, 1, "attack", 31),
			("Shadowstep", 3, 2, "guard", 0),
		],
	},
}

ENEMIES = [
	("The Gatekeeper", 72, [("heavy swing", 17), ("quick jab", 11), ("crushing blow", 22)]),
	("The Ash Hound", 88, [("lunging bite", 19), ("claw rake", 14), ("fierce pounce", 24)]),
	("The Iron Champion", 112, [("measured strike", 20), ("sweeping attack", 25), ("relentless assault", 30)]),
]

SFX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")
SFX_FILES = {
	"ability": os.path.join(SFX_DIR, "ability.wav"),
	"potion": os.path.join(SFX_DIR, "potion.wav"),
	"guard": os.path.join(SFX_DIR, "guard.wav"),
	"victory": os.path.join(SFX_DIR, "victory.wav"),
	"defeat": os.path.join(SFX_DIR, "defeat.wav"),
}


import gi  # type: ignore[reportMissingImports]

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk  # type: ignore


class Battle:
	"""Battle rules and state, independent of GTK widgets."""

	def __init__(self, player_class):
		hero = CLASSES[player_class]
		self.player_class = player_class
		self.max_hp = hero["hp"]
		self.hp = self.max_hp
		self.resource = hero["resource"]
		self.max_energy = hero["energy"] + 4
		self.energy = hero["energy"]
		self.abilities = hero["abilities"]
		self.cooldowns = [0, 0, 0]
		self.potions = 2
		self.turns = 0
		self.total_damage = 0
		self.stage = 1
		self.enemy_turn = 0
		self.completed = False
		self.victory = False
		self._load_enemy()

	def _load_enemy(self):
		self.enemy_name, self.enemy_max_hp, self.attack_pattern = ENEMIES[self.stage - 1]
		self.enemy_hp = self.enemy_max_hp
		self.enemy_turn = 0

	def take_turn(self, action):
		"""Apply one ability, potion, or guard action and the enemy response."""
		if self.completed:
			return "The battle is over. Choose Play Again."

		guarding = False
		selected = None
		outcome = []

		if action[0] == "ability":
			selected = action[1]
			name, cost, _, kind, power = self.abilities[selected]
			if self.cooldowns[selected] > 0:
				return "That ability is on cooldown. Choose another action."
			if self.energy < cost:
				return "Not enough {}. Choose another action.".format(self.resource)
			self.energy -= cost
			if kind == "attack":
				damage = min(power, self.enemy_hp)
				self.enemy_hp -= damage
				self.total_damage += damage
				outcome.append("{} deals {} damage.".format(name, damage))
			elif kind == "heal":
				restored = min(power, self.max_hp - self.hp)
				self.hp += restored
				outcome.append("{} restores {} HP.".format(name, restored))
			else:
				guarding = True
				outcome.append("{} prepares you to reduce the next attack.".format(name))
		elif action[0] == "potion":
			if self.potions < 1:
				return "No healing potions remain. Choose another action."
			if self.hp == self.max_hp:
				return "Your HP is already full. Choose another action."
			self.potions -= 1
			restored = min(35, self.max_hp - self.hp)
			self.hp += restored
			outcome.append("Potion restores {} HP. {} potions remain.".format(
				restored, self.potions
			))
		else:
			guarding = True
			outcome.append("You guard against the next attack.")

		self.turns += 1
		if self.enemy_hp > 0:
			attack_name, attack_power = self.attack_pattern[
				self.enemy_turn % len(self.attack_pattern)
			]
			damage = max(1, attack_power // 3) if guarding else attack_power
			self.hp = max(0, self.hp - damage)
			self.enemy_turn += 1
			outcome.append("{} uses {} for {} damage. Your HP: {} of {}.".format(
				self.enemy_name, attack_name, damage, self.hp, self.max_hp
			))
		else:
			outcome.append("{} is defeated.".format(self.enemy_name))

		for index in range(len(self.cooldowns)):
			if self.cooldowns[index] > 0:
				self.cooldowns[index] -= 1
		if selected is not None:
			self.cooldowns[selected] = self.abilities[selected][2]
		self.energy = min(self.max_energy, self.energy + 2)

		if self.hp <= 0:
			self.completed = True
			outcome.append("You were defeated in stage {}.".format(self.stage))
		elif self.enemy_hp <= 0:
			if self.stage == len(ENEMIES):
				self.completed = True
				self.victory = True
				outcome.append("You cleared the Iron Gauntlet. Victory!")
			else:
				self.stage += 1
				self._load_enemy()
				outcome.append("Stage {} begins. {} enters with {} HP.".format(
					self.stage, self.enemy_name, self.enemy_hp
				))
		outcome.append("You recover 2 {}. Current {}: {} of {}.".format(
			self.resource, self.resource, self.energy, self.max_energy
		))
		return " ".join(outcome)

	def summary(self):
		result = "Victory" if self.victory else "Defeat"
		return "Battle summary: {}. Turns taken: {}. Total damage dealt: {}.".format(
			result, self.turns, self.total_damage
		)


class IronGauntletApp(Gtk.Application):
	def __init__(self):
		super().__init__(application_id="org.example.IronGauntlet")
		self.window = None
		self.battle = None

	def do_activate(self):
		if self.window is None:
			self.window = Gtk.ApplicationWindow(application=self)
			self.window.set_title("Iron Gauntlet")
			self.window.set_default_size(520, 620)
		self.show_class_selection()
		self.window.present()

	def _new_content(self):
		content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
		content.set_margin_top(24)
		content.set_margin_bottom(24)
		content.set_margin_start(24)
		content.set_margin_end(24)
		self.window.set_child(content)
		return content

	def _add_label(self, content, text, heading=False):
		label = Gtk.Label(label=text, xalign=0)
		label.set_wrap(True)
		if heading:
			label.add_css_class("title-2")
		content.append(label)
		return label

	def _add_button(self, content, text, callback):
		button = Gtk.Button(label=text)
		button.set_focusable(True)
		button.connect("clicked", callback)
		content.append(button)
		return button

	def _announce(self, text):
		self.window.announce(text, Gtk.AccessibleAnnouncementPriority.MEDIUM)
		speak(text)

	def show_class_selection(self):
		content = self._new_content()
		self._add_label(content, "Iron Gauntlet", heading=True)
		self._add_label(content, "Choose your class. All controls can be reached with Tab.")
		self.class_buttons = []
		for name, hero in CLASSES.items():
			text = "{} — {} HP, {} {}".format(
				name, hero["hp"], hero["energy"], hero["resource"]
			)
			self.class_buttons.append(
				self._add_button(
					content, text,
					lambda _button, player_class=name: self.start_battle(player_class),
				)
			)
		self.class_buttons[0].grab_focus()
		self._announce("Iron Gauntlet. Choose your class.")

	def start_battle(self, player_class):
		self.battle = Battle(player_class)
		self._build_battle_view(
			"{} enters the Iron Gauntlet. You have 2 healing potions. "
			"Stage 1: {} enters with {} HP.".format(
				player_class, self.battle.enemy_name, self.battle.enemy_hp
			)
		)

	def _build_battle_view(self, announcement):
		content = self._new_content()
		self._add_label(content, "Iron Gauntlet — Stage {}".format(self.battle.stage), heading=True)
		self.player_hp_label = self._add_label(content, "")
		self.enemy_hp_label = self._add_label(content, "")
		self.resource_label = self._add_label(content, "")
		self.outcome_label = self._add_label(content, "")
		self.action_heading = self._add_label(content, "Choose an action", heading=True)

		self.ability_buttons = []
		for index, (name, _, _, _, _) in enumerate(self.battle.abilities):
			button = self._add_button(
				content, "", lambda _button, ability=index: self.take_action(("ability", ability))
			)
			self.ability_buttons.append(button)
		self.potion_button = self._add_button(
			content, "", lambda _button: self.take_action(("potion",))
		)
		self.guard_button = self._add_button(
			content, "Guard against the next attack",
			lambda _button: self.take_action(("guard",)),
		)
		self._refresh_battle_labels()
		self.outcome_label.set_label(announcement)
		self._announce(announcement)
		self.ability_buttons[0].grab_focus()

	def _refresh_battle_labels(self):
		battle = self.battle
		self.player_hp_label.set_label(
			"Player HP: {} of {}".format(battle.hp, battle.max_hp)
		)
		self.enemy_hp_label.set_label(
			"{} HP: {} of {}".format(
				battle.enemy_name, battle.enemy_hp, battle.enemy_max_hp
			)
		)
		self.resource_label.set_label(
			"{}: {} of {}. Healing potions: {}.".format(
				battle.resource.capitalize(), battle.energy, battle.max_energy,
				battle.potions
			)
		)
		for index, button in enumerate(self.ability_buttons):
			name, cost, _, _, _ = battle.abilities[index]
			state = (
				"ready" if battle.cooldowns[index] == 0
				else "cooldown {}".format(battle.cooldowns[index])
			)
			button.set_label("{} — {} {}, {}".format(name, cost, battle.resource, state))
		self.potion_button.set_label(
			"Use a healing potion — {} remaining".format(battle.potions)
		)

	def take_action(self, action):
		if action[0] == "ability":
			play_sfx(SFX_FILES["ability"])
		elif action[0] == "potion":
			play_sfx(SFX_FILES["potion"])
		else:
			play_sfx(SFX_FILES["guard"])

		stage_before = self.battle.stage
		outcome = self.battle.take_turn(action)
		self._refresh_battle_labels()
		self.outcome_label.set_label(outcome)
		if self.battle.completed:
			self._show_battle_result()
		elif self.battle.stage != stage_before:
			self._build_battle_view(outcome)
		else:
			self._announce(outcome)

	def _show_battle_result(self):
		content = self.window.get_child()
		content.remove(self.action_heading)
		for button in self.ability_buttons:
			content.remove(button)
		content.remove(self.potion_button)
		content.remove(self.guard_button)
		summary = self.battle.summary()
		self._add_label(content, summary, heading=True)
		play_sfx(SFX_FILES["victory" if self.battle.victory else "defeat"])
		self._announce(summary)
		button = self._add_button(content, "Play Again — choose a class", self._play_again)
		button.grab_focus()

	def _play_again(self, _button):
		self.show_class_selection()


def main():
	app = IronGauntletApp()
	return app.run(None)


if __name__ == "__main__":
	main()
