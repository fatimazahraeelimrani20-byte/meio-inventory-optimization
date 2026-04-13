# main_person3.py

from analysis import print_full_analysis
from dashboard import build_dashboard

print("=" * 60)
print("  MEIO PROJECT — Person 3: Analysis & Dashboard")
print("=" * 60)

# Step 1: Print full analysis
print("\n📊 Step 1: Running analysis...")
comparison, sensitivity, baseline, meio = print_full_analysis()

# Step 2: Build dashboard
print("\n📊 Step 2: Building dashboard...")
build_dashboard()

print("\n✅ Person 3 complete!")
print("📁 Files created:")
print("   dashboard.html  ← Open this in your browser!")
print("   dashboard.png   ← Image version for report")