City aliases missed mixed-case input. The feed, duplicate key and city query now share one normalizer.
Experience ranges used the last number. Eligibility now uses the lowest number and still accepts fresher and internship text.
Case-sensitive duplicate keys split equivalent posts. The key trims and folds company and title and uses canonical city.
Deduplication also hid eligible rows behind senior ones. The fresher feed keeps the first eligible row per key.
Search orders the retained rows by posted_on. Equal dates keep input order.
I ruled out URL cleanup because URLs play no part in identity. The selected row keeps its original link.
The bare pytest command could not import the package in a clean environment. pytest.ini adds the repository root.
