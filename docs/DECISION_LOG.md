# Decision Log
## Hotel Revenue Management System
**Project ID:** T107 – PS-037

This document records the important technical and design decisions made during the development of the Hotel Revenue Management System.

### 1. Programming Language – Python
**Decision:** Python was selected for application development.

**Reason:** Python provides simple syntax, readability and built-in support for implementing business logic, calculations and data validation.

### 2. Data Storage – CSV Files
**Decision:** CSV files were used for storing project data.

**Reason:** CSV files provide a simple way to store and manage structured information such as room types, seasons, booking channels, allotments and reservations.

### 3. Separate Room Type Management
**Decision:** Four room categories were maintained separately:
- RT-STD – Standard
- RT-DLX – Deluxe
- RT-PRM – Premium
- RT-STE – Suite

**Reason:** This makes it easier to manage room categories, pricing and availability independently.

### 4. Multiple Booking Channels
**Decision:** Three booking channels were implemented:
- DIRECT – 0% commission
- OTA_A – 18% commission
- OTA_B – 22% commission

**Reason:** Different booking channels have different commission rates. Managing them separately helps calculate accurate net revenue.

### 5. Channel-Wise Allotment Management
**Decision:** Room allotments were maintained separately for booking channels.

**Reason:** This helps control room availability and prevents bookings from exceeding the permitted allotment.

### 6. Centralized Booking Management
**Decision:** Booking creation, searching, modification and cancellation were implemented as separate operations.

**Reason:** Separating these operations makes the application easier to maintain, test and manage.

### 7. Pricing and GST Calculation
**Decision:** Pricing rules were implemented with a defined calculation sequence.

**Reason:** Applying long-stay discounts, weekend uplift and GST in the specified order ensures consistent booking calculations.

### 8. Channel Commission Calculation
**Decision:** Commission was calculated according to the selected booking channel.

**Reason:** This allows the system to calculate gross revenue, commission and net revenue accurately.

### 9. Cancellation Policy
**Decision:** Cancellation rules and the specified 48-hour cutoff were incorporated.

**Reason:** This ensures that cancellation requests are processed according to the project's business requirements.

### 10. Automated Testing
**Decision:** Pytest was used for testing the application.

**Reason:** Automated tests help identify errors, verify business rules and ensure that important booking operations work correctly.

### 11. Revenue Reporting
**Decision:** Overall, channel-wise and monthly revenue reports were implemented.

**Reason:** These reports help organize booking information and understand revenue performance.

### 12. Validation and Error Handling
**Decision:** Input validation and business-rule checks were included.

**Reason:** Validation prevents invalid operations and provides meaningful error messages when booking conditions are not satisfied.

---

## Conclusion

These decisions helped create a structured and maintainable Hotel Revenue Management System. The selected technologies and implemented modules support booking management, room availability, pricing calculations, commission handling and revenue reporting.

**Team:** T107  
**Project:** PS-037
