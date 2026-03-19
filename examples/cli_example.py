#!/usr/bin/env python3
"""
CLI examples program for Ancient Science of Numbers library.

This program demonstrates various features of the library using command-line flags.
"""

import argparse
import sys
import os
from pathlib import Path
from typing import Optional

# Add parent directory to path to allow importing the package
sys.path.insert(0, str(Path(__file__).parent.parent))

from ancient_science_of_numbers import (
    analyze_name,
    analyze_birth,
    full_analysis,
)
from ancient_science_of_numbers.core import (
    letter_to_number,
    reduce_number,
    calculate_name_number,
    calculate_birth_number,
)
from ancient_science_of_numbers.harmonies import (
    get_harmony_group,
    are_in_harmony,
    get_harmony_numbers,
)
from ancient_science_of_numbers.letters import (
    get_cornerstone,
    get_keystone,
    get_capstone,
    is_living_letter,
    get_letter_characteristics,
    analyze_name_structure,
)
from ancient_science_of_numbers.cycles import (
    calculate_cycles,
    get_current_cycle,
    get_cycle_by_letter,
)
from ancient_science_of_numbers.colors import get_color_for_number
from ancient_science_of_numbers.keynotes import get_keynote_for_number


def print_name_analysis(name: str, preserve_master: bool = True):
    """Print comprehensive name analysis."""
    result = analyze_name(name, preserve_master)
    
    print("\n" + "="*60)
    print(f"NAME ANALYSIS: {result.name}")
    print("="*60)
    print(f"Name Number: {result.name_number}")
    if result.name_number != result.name_number_reduced:
        print(f"Reduced: {result.name_number_reduced}")
    
    print(f"\nStructure:")
    print(f"  Cornerstone (First Letter): {result.cornerstone} = {result.cornerstone_number}")
    print(f"  Keystone (Middle Letter): {result.keystone} = {result.keystone_number}")
    print(f"  Capstone (Last Letter): {result.capstone} = {result.capstone_number}")
    print(f"  Is Perfect: {'Yes' if result.is_perfect else 'No'}")
    
    print(f"\nHarmony Group: {result.harmony_group} ({get_harmony_numbers(result.harmony_group) if result.harmony_group else 'N/A'})")
    print(f"Color: {result.color}")
    print(f"Keynote: {result.keynote}")
    
    print(f"\nLetters: {', '.join(result.letters)}")
    
    print(f"\nCycles ({len(result.cycles)} total):")
    for i, cycle in enumerate(result.cycles, 1):
        living = " (Living Letter)" if cycle.get('is_living') else ""
        print(f"  {i}. {cycle['letter']} = {cycle['number']}{living}")
        if cycle.get('characteristics'):
            print(f"     Characteristics: {', '.join(cycle['characteristics'][:3])}")


def print_birth_analysis(day: int, month: Optional[int] = None, 
                        year: Optional[int] = None, preserve_master: bool = True):
    """Print comprehensive birth analysis."""
    result = analyze_birth(day, month, year, preserve_master)
    
    print("\n" + "="*60)
    print("BIRTH ANALYSIS")
    print("="*60)
    if year:
        print(f"Birth Date: {month}/{day}/{year}")
    elif month:
        print(f"Birth Date: {month}/{day}")
    else:
        print(f"Birth Day: {day}")
    
    print(f"Birth Number: {result.birth_number}")
    if result.birth_number != result.birth_number_reduced:
        print(f"Reduced: {result.birth_number_reduced}")
    
    print(f"\nHarmony Group: {result.harmony_group} ({get_harmony_numbers(result.harmony_group) if result.harmony_group else 'N/A'})")
    print(f"Color: {result.color}")
    print(f"Keynote: {result.keynote}")


def print_full_analysis(name: str, day: int, month: Optional[int] = None,
                        year: Optional[int] = None, preserve_master: bool = True):
    """Print complete analysis combining name and birth."""
    result = full_analysis(name, day, month, year, preserve_master)
    
    print_name_analysis(name, preserve_master)
    print_birth_analysis(day, month, year, preserve_master)
    
    print("\n" + "="*60)
    print("HARMONY ANALYSIS")
    print("="*60)
    print(f"Name Number: {result.name_analysis.name_number}")
    print(f"Birth Number: {result.birth_analysis.birth_number}")
    print(f"In Harmony: {'Yes [HARMONIOUS]' if result.are_in_harmony else 'No [NOT HARMONIOUS]'}")
    
    if result.name_analysis.harmony_group == result.birth_analysis.harmony_group:
        print(f"Both belong to Harmony Group {result.name_analysis.harmony_group}")
    
    print(f"\nRecommendations:")
    for rec in result.recommendations:
        print(f"  - {rec}")


def print_letter_info(letter: str):
    """Print detailed information about a letter."""
    letter = letter.upper()
    
    print("\n" + "="*60)
    print(f"LETTER ANALYSIS: {letter}")
    print("="*60)
    
    try:
        number = letter_to_number(letter)
        print(f"Numerical Value: {number}")
        
        char = get_letter_characteristics(letter)
        if char:
            print(f"\nHarmony Group: {char.get('harmony', 'N/A')}")
            print(f"Living Letter: {'Yes' if char.get('living', False) else 'No'}")
            
            if char.get('characteristics'):
                print(f"\nCharacteristics:")
                for ch in char['characteristics']:
                    print(f"  - {ch}")
        else:
            print("No additional characteristics found.")
        
        color = get_color_for_number(number)
        keynote = get_keynote_for_number(number)
        if color:
            print(f"\nColor: {color}")
        if keynote:
            print(f"Keynote: {keynote}")
            
    except ValueError as e:
        print(f"Error: {e}")


def print_cycles_info(name: str, age: Optional[int] = None):
    """Print cycle information for a name."""
    print("\n" + "="*60)
    print(f"CYCLE ANALYSIS: {name}")
    print("="*60)
    
    cycles = calculate_cycles(name)
    print(f"Total Cycles: {len(cycles)}")
    
    print(f"\nAll Cycles:")
    for cycle in cycles:
        living = " (Living Letter)" if cycle.get('is_living') else ""
        print(f"  Position {cycle['position']}: {cycle['letter']} = {cycle['number']}{living}")
    
    if age is not None:
        current = get_current_cycle(name, age=age)
        if current:
            print(f"\nCurrent Cycle (Age {age}):")
            print(f"  Letter: {current['letter']}")
            print(f"  Number: {current['number']}")
            print(f"  Position: {current['position']}")


def print_harmony_info(number1: int, number2: Optional[int] = None):
    """Print harmony information."""
    print("\n" + "="*60)
    print("HARMONY ANALYSIS")
    print("="*60)
    
    group1 = get_harmony_group(number1)
    if group1:
        print(f"Number {number1}:")
        print(f"  Harmony Group: {group1}")
        print(f"  Numbers in Group: {get_harmony_numbers(group1)}")
        color = get_color_for_number(number1)
        if color:
            print(f"  Color: {color}")
    
    if number2 is not None:
        group2 = get_harmony_group(number2)
        if group2:
            print(f"\nNumber {number2}:")
            print(f"  Harmony Group: {group2}")
            print(f"  Numbers in Group: {get_harmony_numbers(group2)}")
            color = get_color_for_number(number2)
            if color:
                print(f"  Color: {color}")
        
        print(f"\nHarmony Check:")
        if are_in_harmony(number1, number2):
            print(f"  [YES] Numbers {number1} and {number2} are in harmony!")
        else:
            print(f"  [NO] Numbers {number1} and {number2} are NOT in harmony")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Ancient Science of Numbers - CLI Examples",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Analyze a name
  python cli_example.py --name "John Doe"
  
  # Analyze birth date
  python cli_example.py --birth 15 8 1990
  
  # Full analysis
  python cli_example.py --full "John Doe" --birth 15 8 1990
  
  # Letter information
  python cli_example.py --letter A
  
  # Cycle analysis
  python cli_example.py --cycles "John Doe" --age 25
  
  # Harmony check
  python cli_example.py --harmony 5 7
        """
    )
    
    # Main action flags
    parser.add_argument('--name', type=str, metavar='NAME',
                       help='Analyze a name')
    parser.add_argument('--birth', nargs='+', type=int, metavar='NUM',
                       help='Analyze birth date (day [month] [year])')
    parser.add_argument('--full', type=str, metavar='NAME',
                       help='Full analysis (requires --birth)')
    parser.add_argument('--letter', type=str, metavar='LETTER',
                       help='Get information about a specific letter')
    parser.add_argument('--cycles', type=str, metavar='NAME',
                       help='Show cycle information for a name')
    parser.add_argument('--harmony', nargs='+', type=int, metavar='NUM',
                       help='Check harmony between numbers (1 or 2 numbers)')
    
    # Options
    parser.add_argument('--age', type=int, metavar='AGE',
                       help='Age for cycle calculation')
    parser.add_argument('--no-master', action='store_true',
                       help='Do not preserve master numbers (11, 22, 33)')
    parser.add_argument('--reduce', type=int, metavar='NUMBER',
                       help='Reduce a number to single digit')
    parser.add_argument('--letter-value', type=str, metavar='LETTER',
                       help='Get numerical value of a letter')
    
    args = parser.parse_args()
    
    preserve_master = not args.no_master
    
    # Handle different actions
    if args.name:
        print_name_analysis(args.name, preserve_master)
    
    elif args.birth:
        day = args.birth[0]
        month = args.birth[1] if len(args.birth) > 1 else None
        year = args.birth[2] if len(args.birth) > 2 else None
        print_birth_analysis(day, month, year, preserve_master)
    
    elif args.full:
        if not args.birth:
            print("Error: --full requires --birth", file=sys.stderr)
            sys.exit(1)
        day = args.birth[0]
        month = args.birth[1] if len(args.birth) > 1 else None
        year = args.birth[2] if len(args.birth) > 2 else None
        print_full_analysis(args.full, day, month, year, preserve_master)
    
    elif args.letter:
        print_letter_info(args.letter)
    
    elif args.cycles:
        print_cycles_info(args.cycles, args.age)
    
    elif args.harmony:
        if len(args.harmony) == 1:
            print_harmony_info(args.harmony[0])
        elif len(args.harmony) == 2:
            print_harmony_info(args.harmony[0], args.harmony[1])
        else:
            print("Error: --harmony requires 1 or 2 numbers", file=sys.stderr)
            sys.exit(1)
    
    elif args.reduce:
        reduced = reduce_number(args.reduce, preserve_master)
        print(f"\nNumber: {args.reduce}")
        print(f"Reduced: {reduced}")
        if reduced != args.reduce:
            print(f"Calculation: {args.reduce} -> {reduced}")
    
    elif args.letter_value:
        try:
            value = letter_to_number(args.letter_value)
            print(f"\nLetter: {args.letter_value.upper()}")
            print(f"Value: {value}")
        except ValueError as e:
            print(f"Error: {e}", file=sys.stderr)
            sys.exit(1)
    
    else:
        parser.print_help()
        print("\n" + "="*60)
        print("No action specified. Use one of the flags above.")
        print("="*60)


if __name__ == '__main__':
    main()

