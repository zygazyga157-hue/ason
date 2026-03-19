#!/usr/bin/env python3
"""
Full interpretation with birth date analysis.
"""

import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))

from ancient_science_of_numbers import full_analysis
from ancient_science_of_numbers.cycles import get_current_cycle, calculate_cycles
from ancient_science_of_numbers.harmonies import get_harmony_group, get_harmony_numbers, are_in_harmony


def full_interpretation(name: str, day: int, month: int, year: int, age: int):
    """Provide comprehensive interpretation."""
    result = full_analysis(name, day, month, year, preserve_master=True)
    
    print("\n" + "="*70)
    print("COMPREHENSIVE NUMEROLOGY ANALYSIS")
    print("="*70)
    print(f"Name: {name}")
    print(f"Birth Date: {month}/{day}/{year}")
    print(f"Current Age: {age}")
    
    # Name Analysis
    print("\n" + "-"*70)
    print("NAME ANALYSIS")
    print("-"*70)
    print(f"Name Number: {result.name_analysis.name_number}")
    print(f"Harmony Group: {result.name_analysis.harmony_group} - {get_harmony_numbers(result.name_analysis.harmony_group) if result.name_analysis.harmony_group else 'N/A'}")
    print(f"Color: {result.name_analysis.color}")
    print(f"Keynote: {result.name_analysis.keynote}")
    
    print(f"\nName Structure:")
    print(f"  Cornerstone (First): {result.name_analysis.cornerstone} = {result.name_analysis.cornerstone_number}")
    print(f"  Keystone (Middle): {result.name_analysis.keystone} = {result.name_analysis.keystone_number}")
    print(f"  Capstone (Last): {result.name_analysis.capstone} = {result.name_analysis.capstone_number}")
    print(f"  Structure Status: {'PERFECT [All in harmony]' if result.name_analysis.is_perfect else 'NOT PERFECT [Areas for growth]'}")
    
    # Birth Analysis
    print("\n" + "-"*70)
    print("BIRTH ANALYSIS")
    print("-"*70)
    print(f"Birth Number: {result.birth_analysis.birth_number}")
    print(f"Harmony Group: {result.birth_analysis.harmony_group} - {get_harmony_numbers(result.birth_analysis.harmony_group) if result.birth_analysis.harmony_group else 'N/A'}")
    print(f"Color: {result.birth_analysis.color}")
    print(f"Keynote: {result.birth_analysis.keynote}")
    
    # Harmony Analysis
    print("\n" + "-"*70)
    print("HARMONY ANALYSIS")
    print("-"*70)
    print(f"Name Number: {result.name_analysis.name_number} (Group {result.name_analysis.harmony_group})")
    print(f"Birth Number: {result.birth_analysis.birth_number} (Group {result.birth_analysis.harmony_group})")
    
    if result.are_in_harmony:
        print(f"\n[YES] Name and Birth are IN HARMONY!")
        print("  This is a very favorable combination. Your name and birth")
        print("  numbers work together harmoniously, creating positive vibrations.")
    else:
        print(f"\n[NO] Name and Birth are NOT in harmony.")
        print("  Your name and birth numbers belong to different harmony groups.")
        print("  This doesn't mean negative - it may indicate:")
        print("  - Areas where you need to work harder to achieve balance")
        print("  - Opportunities for personal growth and development")
        print("  - The need to consciously align your actions with your natural tendencies")
    
    if result.name_analysis.harmony_group == result.birth_analysis.harmony_group:
        print(f"\n  Both belong to the same Harmony Group {result.name_analysis.harmony_group}!")
    
    # Current Cycle
    current = get_current_cycle(name, age=age)
    if current:
        print("\n" + "-"*70)
        print(f"CURRENT CYCLE (Age {age})")
        print("-"*70)
        print(f"Cycle Position: {current['position']} of {len(result.name_analysis.cycles)}")
        print(f"Letter: {current['letter']}")
        print(f"Number: {current['number']}")
        
        cycle_harmony = get_harmony_group(current['number'])
        if cycle_harmony:
            print(f"Harmony Group: {cycle_harmony} - {get_harmony_numbers(cycle_harmony)}")
        
        # Check if current cycle is in harmony with name/birth
        cycle_in_harmony_with_name = are_in_harmony(current['number'], result.name_analysis.name_number)
        cycle_in_harmony_with_birth = are_in_harmony(current['number'], result.birth_analysis.birth_number)
        
        print(f"\nCycle Harmony:")
        print(f"  With Name Number: {'YES' if cycle_in_harmony_with_name else 'NO'}")
        print(f"  With Birth Number: {'YES' if cycle_in_harmony_with_birth else 'NO'}")
        
        if cycle_in_harmony_with_name and cycle_in_harmony_with_birth:
            print("\n  [EXCELLENT] Your current cycle is in harmony with both name and birth!")
        elif cycle_in_harmony_with_name or cycle_in_harmony_with_birth:
            print("\n  [GOOD] Your current cycle is in harmony with one of your core numbers.")
        else:
            print("\n  [NOTE] Your current cycle is not in harmony with your core numbers.")
            print("  This may indicate a period of challenge or growth.")
    
    # Recommendations
    print("\n" + "-"*70)
    print("RECOMMENDATIONS & INSIGHTS")
    print("-"*70)
    for rec in result.recommendations:
        print(f"  - {rec}")
    
    # Number interpretations
    print("\n" + "-"*70)
    print("NUMBER INTERPRETATIONS")
    print("-"*70)
    
    interpretations = {
        1: "Leadership, independence, new beginnings. Be a pioneer.",
        2: "Cooperation, diplomacy, partnership. Work with others.",
        3: "Creativity, expression, communication. Share your gifts.",
        4: "Foundation, stability, organization. Build solid structures.",
        5: "Freedom, change, adventure. Embrace new experiences.",
        6: "Harmony, responsibility, service. Care for others.",
        7: "Spirituality, introspection, wisdom. Seek inner truth.",
        8: "Material success, authority, achievement. Focus on goals.",
        9: "Humanitarianism, completion, universal love. Serve humanity.",
    }
    
    print(f"\nName Number {result.name_analysis.name_number}:")
    if result.name_analysis.name_number in interpretations:
        print(f"  {interpretations[result.name_analysis.name_number]}")
    
    print(f"\nBirth Number {result.birth_analysis.birth_number}:")
    if result.birth_analysis.birth_number in interpretations:
        print(f"  {interpretations[result.birth_analysis.birth_number]}")
    
    if current:
        print(f"\nCurrent Cycle Number {current['number']}:")
        if current['number'] in interpretations:
            print(f"  {interpretations[current['number']]}")
    
    # Living Letters
    from ancient_science_of_numbers.letters import is_living_letter
    living_count = sum(1 for letter in result.name_analysis.letters if is_living_letter(letter))
    print(f"\nLiving Letters: {living_count} out of {len(result.name_analysis.letters)}")
    if living_count > len(result.name_analysis.letters) * 0.3:
        print("  [STRONG] You have many Living Letters - indicates strong life force and vitality.")
    
    print("\n" + "="*70)
    print("END OF ANALYSIS")
    print("="*70)


if __name__ == '__main__':
    if len(sys.argv) < 6:
        print("Usage: python full_interpretation.py <name> <day> <month> <year> <age>")
        print("Example: python full_interpretation.py 'John Doe' 15 8 1990 25")
        sys.exit(1)
    
    name = sys.argv[1]
    day = int(sys.argv[2])
    month = int(sys.argv[3])
    year = int(sys.argv[4])
    age = int(sys.argv[5])
    
    full_interpretation(name, day, month, year, age)

