AE TOP UP — সম্পূর্ণ ওয়েবসাইট + অর্ডার সিস্টেম

ফাইল:
- app.py: Flask backend, API, database, admin login
- templates/index.html: customer website, package list, order form, tracking
- templates/login.html: admin login
- templates/admin.html: admin order dashboard
- static/style.css: black/gold design
- requirements.txt: Python dependencies
- render.yaml: Render Blueprint (web service + PostgreSQL database)

Render-এ প্রকাশ:
1) ZIP extract করে সব ফাইল GitHub repository-এর root-এ upload/commit করুন।
2) Render Dashboard > New > Blueprint নির্বাচন করে ওই repository connect করুন।
3) render.yaml থেকে service ও database তৈরি হবে।
4) Deploy-এর সময় ADMIN_PASSWORD চাইলে শক্তিশালী আলাদা password দিন। এটি কাউকে দেবেন না।
5) Deploy শেষে Render service URL খুলুন। Admin: /admin/login
6) Environment-এ ADMIN_PASSWORD সেট আছে নিশ্চিত করুন।

গুরুত্বপূর্ণ:
- bKash/Nagad নম্বর ও প্যাকেজের দাম app.py-তে দেওয়া আছে।
- পেমেন্ট স্বয়ংক্রিয়ভাবে যাচাই হয় না। Admin-কে bKash/Nagad অ্যাপে লেনদেন যাচাই করে তারপর Approve করতে হবে।
- এটি Free Fire-এ স্বয়ংক্রিয় top-up করে না; এটি অর্ডার ও পেমেন্ট ম্যানেজমেন্ট সিস্টেম।
- Render free PostgreSQL-এর মেয়াদ/সীমা থাকতে পারে; দীর্ঘমেয়াদি ব্যবসার জন্য ব্যাকআপ ও paid database বিবেচনা করুন।
- ADMIN_PASSWORD এবং SECRET_KEY কখনো GitHub-এ লিখবেন না।
