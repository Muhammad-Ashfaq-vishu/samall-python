"""
Mini RPG Battle Game
A small Python project demonstrating OOP with classes.
"""

import random


# ─────────────────────────────────────────────
#  Weapon class
# ─────────────────────────────────────────────
class Weapon:
    def __init__(self, name: str, min_damage: int, max_damage: int):
        self.name = name
        self.min_damage = min_damage
        self.max_damage = max_damage

    def roll_damage(self) -> int:
        return random.randint(self.min_damage, self.max_damage)

    def __str__(self):
        return f"{self.name} ({self.min_damage}–{self.max_damage} dmg)"


# ─────────────────────────────────────────────
#  Character base class
# ─────────────────────────────────────────────
class Character:
    def __init__(self, name: str, hp: int, weapon: Weapon):
        self.name = name
        self.max_hp = hp
        self.hp = hp
        self.weapon = weapon

    @property
    def is_alive(self) -> bool:
        return self.hp > 0

    def attack(self, target: "Character") -> int:
        damage = self.weapon.roll_damage()
        target.hp = max(0, target.hp - damage)
        print(f"  ⚔  {self.name} hits {target.name} with {self.weapon.name} for {damage} damage!")
        return damage

    def heal(self, amount: int) -> None:
        healed = min(amount, self.max_hp - self.hp)
        self.hp += healed
        print(f"  💚 {self.name} heals {healed} HP  (HP: {self.hp}/{self.max_hp})")

    def status(self) -> str:
        bar_len = 20
        filled = int(bar_len * self.hp / self.max_hp)
        bar = "█" * filled + "░" * (bar_len - filled)
        return f"{self.name:10s}  [{bar}] {self.hp}/{self.max_hp} HP"

    def __str__(self):
        return f"{self.name} (HP:{self.hp}/{self.max_hp}, Weapon:{self.weapon})"


# ─────────────────────────────────────────────
#  Subclasses with special abilities
# ─────────────────────────────────────────────
class Warrior(Character):
    """Warriors can go into a Rage that doubles next attack damage."""

    def __init__(self, name: str):
        super().__init__(name, hp=120, weapon=Weapon("Battle Axe", 15, 30))
        self.raging = False

    def rage(self) -> None:
        self.raging = True
        print(f"  🔥 {self.name} enters a RAGE!")

    def attack(self, target: "Character") -> int:
        if self.raging:
            damage = self.weapon.roll_damage() * 2
            target.hp = max(0, target.hp - damage)
            print(f"  💥 RAGE STRIKE! {self.name} crushes {target.name} for {damage} damage!")
            self.raging = False
            return damage
        return super().attack(target)


class Mage(Character):
    """Mages have a spell that deals guaranteed high damage but costs HP."""

    def __init__(self, name: str):
        super().__init__(name, hp=80, weapon=Weapon("Staff", 10, 20))
        self.mana = 3  # limited spell casts

    def fireball(self, target: "Character") -> int:
        if self.mana <= 0:
            print(f"  ✨ {self.name} has no mana left!")
            return self.attack(target)
        damage = random.randint(35, 50)
        target.hp = max(0, target.hp - damage)
        self.mana -= 1
        print(f"  🔮 {self.name} casts FIREBALL on {target.name} for {damage} damage! (Mana: {self.mana})")
        return damage


class Rogue(Character):
    """Rogues have a 30% chance to strike twice per turn."""

    def __init__(self, name: str):
        super().__init__(name, hp=90, weapon=Weapon("Twin Daggers", 8, 18))

    def attack(self, target: "Character") -> int:
        damage = super().attack(target)
        if random.random() < 0.30:
            print(f"  🗡  {self.name} triggers DOUBLE STRIKE!")
            damage += super().attack(target)
        return damage


# ─────────────────────────────────────────────
#  Battle engine
# ─────────────────────────────────────────────
class Battle:
    def __init__(self, fighter1: Character, fighter2: Character):
        self.fighters = [fighter1, fighter2]
        self.round = 0

    def _print_status(self):
        print(f"\n{'─'*48}")
        for f in self.fighters:
            print(f"  {f.status()}")
        print(f"{'─'*48}\n")

    def _take_turn(self, attacker: Character, defender: Character):
        # Mages prefer fireball; Warriors rage every 3 rounds
        if isinstance(attacker, Mage) and attacker.mana > 0 and random.random() < 0.6:
            attacker.fireball(defender)
        elif isinstance(attacker, Warrior) and self.round % 3 == 0:
            attacker.rage()
            attacker.attack(defender)
        else:
            attacker.attack(defender)

        # Small chance to self-heal if low HP
        if attacker.hp < attacker.max_hp * 0.3 and random.random() < 0.4:
            attacker.heal(random.randint(10, 20))

    def run(self) -> Character:
        print(f"\n{'═'*48}")
        print(f"  ⚔  BATTLE START: {self.fighters[0].name} vs {self.fighters[1].name}")
        print(f"{'═'*48}")

        while all(f.is_alive for f in self.fighters):
            self.round += 1
            print(f"\n  [ Round {self.round} ]")

            a, b = self.fighters  # attacker order
            self._take_turn(a, b)
            if b.is_alive:
                self._take_turn(b, a)

            self._print_status()

            if self.round > 50:  # safety cap
                print("  Draw — the battle drags on forever!")
                return None

        winner = next(f for f in self.fighters if f.is_alive)
        print(f"\n🏆  {winner.name} wins the battle!\n")
        return winner


# ─────────────────────────────────────────────
#  Main
# ─────────────────────────────────────────────
def main():
    print("Welcome to Mini RPG Battle!\n")
    print("Choose your hero:")
    print("  1. Warrior (Aldric) — 120 HP, Battle Axe, Rage ability")
    print("  2. Mage   (Seraphel) — 80 HP, Staff, Fireball spell")
    print("  3. Rogue  (Sable)   — 90 HP, Twin Daggers, Double Strike\n")

    choice = input("Enter 1, 2, or 3: ").strip()

    heroes = {"1": Warrior("Aldric"), "2": Mage("Seraphel"), "3": Rogue("Sable")}
    hero = heroes.get(choice, Warrior("Aldric"))

    # Opponent is always a Warrior boss
    boss = Warrior("Grimthorn")
    boss.max_hp = 150
    boss.hp = 150

    print(f"\nYou chose: {hero}")
    print(f"Opponent:  {boss}\n")

    battle = Battle(hero, boss)
    winner = battle.run()

    if winner == hero:
        print("🎉 Victory! You defeated the boss!")
    elif winner == boss:
        print("💀 Defeat... Better luck next time.")
    else:
        print("🤝 It's a draw!")


if __name__ == "__main__"
    main()
