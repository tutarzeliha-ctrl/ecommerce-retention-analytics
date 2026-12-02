"""RFM segmentation on the dbt mart (dim_customers). Saves assets/rfm_segmentation.png."""
import matplotlib.pyplot as plt

from mart import load_customers, rfm_segments

customers = load_customers()
segments = rfm_segments(customers)
counts = segments["rfm_segment"].value_counts()

print("RFM segments (customers not churned):")
print(counts.to_string())

plt.figure(figsize=(8, 5))
counts.plot(kind="bar", color="#2b5c8f")
plt.title("Customer distribution by RFM segment", fontsize=12, fontweight="bold")
plt.ylabel("Customers")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig("assets/rfm_segmentation.png")
print("Saved assets/rfm_segmentation.png")
