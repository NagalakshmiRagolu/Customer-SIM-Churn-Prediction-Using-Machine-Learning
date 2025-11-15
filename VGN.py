<<<<<<< HEAD
<<<<<<< HEAD
'''
This module performs detailed cardinality analysis with Matplotlib & Seaborn visuals.
'''

import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sys
import os


def cardinality_analysis(df, logger):
    try:
        logger.info("Starting Cardinality Analysis...")

        total_rows = len(df)
        summary = []

# Calculate cardinality details for each column
        for col in df.columns:
            unique_count = df[col].nunique(dropna=True)
            missing_count = df[col].isna().sum()
            unique_ratio = round((unique_count / total_rows) * 100, 2)

# Determine cardinality level
            if unique_ratio < 5:
                level = "Low Cardinality"
            elif 5 <= unique_ratio < 40:
                level = "Medium Cardinality"
            else:
                level = "High Cardinality"
            id_flag = "Yes" if unique_count == total_rows else "No"
            summary.append({"Column Name": col,"Data Type": df[col].dtype,"Unique Values": unique_count,"Missing Values": missing_count,
                             "Unique Ratio (%)": unique_ratio,"Cardinality Level": level,"Possible ID Column": id_flag})
        cardinality_df = pd.DataFrame(summary)
        cardinality_df.sort_values(by="Unique Ratio (%)", ascending=False, inplace=True)
        logger.info("Cardinality Analysis Summary:")
        logger.info(f"\n{cardinality_df}")
        output_dir = r"C:\INTERNSHIP_VIHARATECH\INTERN_PR1\visualizations_JPEZ"
        os.makedirs(output_dir, exist_ok=True)

  # Visualization of Cardinality Distribution
        plt.figure(figsize=(16, 9))
        sns.barplot(x="Unique Ratio (%)",y="Column Name",data=cardinality_df,hue="Cardinality Level",palette="viridis")
        plt.title("Cardinality Ratio per Feature", fontsize=16, fontweight='bold')
        plt.xlabel("Unique Ratio (%)", fontsize=12)
        plt.ylabel("Column Name", fontsize=12)
        plt.legend(title="Cardinality Level")
        plt.tight_layout()
        bar_path = os.path.join(output_dir, "Cardinality_Ratio_Per_Feature.jpeg")
        plt.savefig(bar_path, format="jpeg", dpi=300)
        plt.show()
        plt.close()
        logger.info(f"Bar plot saved at: {bar_path}")

    # Pie Chart — Distribution of Low / Medium / High Cardinality
        plt.figure(figsize=(7, 7))
        level_counts = cardinality_df["Cardinality Level"].value_counts()
        colors = sns.color_palette("coolwarm", len(level_counts))
        plt.pie(level_counts, labels=level_counts.index, autopct='%1.1f%%', startangle=120, colors=colors)
        plt.title("Proportion of Cardinality Levels", fontsize=15, fontweight='bold')
        pie_path = os.path.join(output_dir, "Proportion_of_Cardinality_Levels.jpeg")
        plt.savefig(pie_path, format="jpeg", dpi=300)
        plt.show()
        plt.close()
        logger.info(f"Pie chart saved at: {pie_path}")

    # Heatmap — Unique Ratios by Column
        plt.figure(figsize=(10, 6))
        sns.heatmap(cardinality_df[["Unique Ratio (%)"]].set_index(cardinality_df["Column Name"]),
              annot=True, cmap="YlGnBu", cbar=True, fmt=".2f")
        plt.title("Heatmap of Feature Cardinality Ratios", fontsize=15, fontweight='bold')
        plt.ylabel("Features")
        plt.tight_layout()
        heatmap_path = os.path.join(output_dir, "Heatmap_of_Cardinality_Ratios.jpeg")
        plt.savefig(heatmap_path, format="jpeg", dpi=300)
        plt.show()
        plt.close()
        logger.info(f"Heatmap saved at: {heatmap_path}")

    # Log key insights
        high_card = cardinality_df[cardinality_df["Cardinality Level"] == "High Cardinality"]
        low_card = cardinality_df[cardinality_df["Cardinality Level"] == "Low Cardinality"]
        medium_card = cardinality_df[cardinality_df["Cardinality Level"] == "Medium Cardinality"]
        logger.info(f"High Cardinality Columns ({len(high_card)}): {high_card['Column Name'].tolist()}")
        logger.info(f"Medium Cardinality Columns ({len(medium_card)}): {medium_card['Column Name'].tolist()}")
        logger.info(f"Low Cardinality Columns ({len(low_card)}): {low_card['Column Name'].tolist()}")
        logger.info("Cardinality Analysis Completed Successfully.")

        return cardinality_df

    except Exception as e:
        e_t, e_m, e_lin = sys.exc_info()
        logger.info(f"Error from line no {e_lin.tb_lineno} because {e_m}:")
=======
=======
>>>>>>> 60fde6a5 (Initial upload for Customer SIM Churn Prediction project)
'''
This module performs detailed cardinality analysis with Matplotlib & Seaborn visuals.
'''

import warnings
warnings.filterwarnings('ignore')

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import sys
import os


def cardinality_analysis(df, logger):
    try:
        logger.info("Starting Cardinality Analysis...")

        total_rows = len(df)
        summary = []

# Calculate cardinality details for each column
        for col in df.columns:
            unique_count = df[col].nunique(dropna=True)
            missing_count = df[col].isna().sum()
            unique_ratio = round((unique_count / total_rows) * 100, 2)

# Determine cardinality level
            if unique_ratio < 5:
                level = "Low Cardinality"
            elif 5 <= unique_ratio < 40:
                level = "Medium Cardinality"
            else:
                level = "High Cardinality"
            id_flag = "Yes" if unique_count == total_rows else "No"
            summary.append({"Column Name": col,"Data Type": df[col].dtype,"Unique Values": unique_count,"Missing Values": missing_count,
                             "Unique Ratio (%)": unique_ratio,"Cardinality Level": level,"Possible ID Column": id_flag})
        cardinality_df = pd.DataFrame(summary)
        cardinality_df.sort_values(by="Unique Ratio (%)", ascending=False, inplace=True)
        logger.info("Cardinality Analysis Summary:")
        logger.info(f"\n{cardinality_df}")
        output_dir = r"C:\INTERNSHIP_VIHARATECH\INTERN_PR1\visualizations_JPEZ"
        os.makedirs(output_dir, exist_ok=True)

  # Visualization of Cardinality Distribution
        plt.figure(figsize=(16, 9))
        sns.barplot(x="Unique Ratio (%)",y="Column Name",data=cardinality_df,hue="Cardinality Level",palette="viridis")
        plt.title("Cardinality Ratio per Feature", fontsize=16, fontweight='bold')
        plt.xlabel("Unique Ratio (%)", fontsize=12)
        plt.ylabel("Column Name", fontsize=12)
        plt.legend(title="Cardinality Level")
        plt.tight_layout()
        bar_path = os.path.join(output_dir, "Cardinality_Ratio_Per_Feature.jpeg")
        plt.savefig(bar_path, format="jpeg", dpi=300)
        plt.show()
        plt.close()
        logger.info(f"Bar plot saved at: {bar_path}")

    # Pie Chart — Distribution of Low / Medium / High Cardinality
        plt.figure(figsize=(7, 7))
        level_counts = cardinality_df["Cardinality Level"].value_counts()
        colors = sns.color_palette("coolwarm", len(level_counts))
        plt.pie(level_counts, labels=level_counts.index, autopct='%1.1f%%', startangle=120, colors=colors)
        plt.title("Proportion of Cardinality Levels", fontsize=15, fontweight='bold')
        pie_path = os.path.join(output_dir, "Proportion_of_Cardinality_Levels.jpeg")
        plt.savefig(pie_path, format="jpeg", dpi=300)
        plt.show()
        plt.close()
        logger.info(f"Pie chart saved at: {pie_path}")

    # Heatmap — Unique Ratios by Column
        plt.figure(figsize=(10, 6))
        sns.heatmap(cardinality_df[["Unique Ratio (%)"]].set_index(cardinality_df["Column Name"]),
              annot=True, cmap="YlGnBu", cbar=True, fmt=".2f")
        plt.title("Heatmap of Feature Cardinality Ratios", fontsize=15, fontweight='bold')
        plt.ylabel("Features")
        plt.tight_layout()
        heatmap_path = os.path.join(output_dir, "Heatmap_of_Cardinality_Ratios.jpeg")
        plt.savefig(heatmap_path, format="jpeg", dpi=300)
        plt.show()
        plt.close()
        logger.info(f"Heatmap saved at: {heatmap_path}")

    # Log key insights
        high_card = cardinality_df[cardinality_df["Cardinality Level"] == "High Cardinality"]
        low_card = cardinality_df[cardinality_df["Cardinality Level"] == "Low Cardinality"]
        medium_card = cardinality_df[cardinality_df["Cardinality Level"] == "Medium Cardinality"]
        logger.info(f"High Cardinality Columns ({len(high_card)}): {high_card['Column Name'].tolist()}")
        logger.info(f"Medium Cardinality Columns ({len(medium_card)}): {medium_card['Column Name'].tolist()}")
        logger.info(f"Low Cardinality Columns ({len(low_card)}): {low_card['Column Name'].tolist()}")
        logger.info("Cardinality Analysis Completed Successfully.")

        return cardinality_df

    except Exception as e:
        e_t, e_m, e_lin = sys.exc_info()
        logger.info(f"Error from line no {e_lin.tb_lineno} because {e_m}:")
<<<<<<< HEAD
>>>>>>> 2a5059e1 (Initial upload for Customer SIM Churn Prediction project)
=======
>>>>>>> 60fde6a5 (Initial upload for Customer SIM Churn Prediction project)
