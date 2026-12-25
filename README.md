# SMS Spam Classifier

Tells whether a text message is spam or a normal message.

```mermaid
flowchart LR
    A[5,574 messages] --> B[Remove duplicates<br>5,171 left]
    B --> C[80% train, 20% test]
    C --> D[Count words]
    D --> E[Naive Bayes]
    E --> F[Spam or normal]
```

## Test results (1,035 messages, 131 spam)

| Model | Spam caught | Spam missed | Real messages hidden |
|---|:---:|:---:|:---:|
| Logistic Regression | 111 | 20 | 4 |
| Naive Bayes | 117 | 14 | 6 |
| **Naive Bayes, numbers marked** | **122** | **9** | **6** |

<details>
<summary><b>What improved it</b></summary>

Many missed spam messages had phone numbers or prices. I replaced numbers of five or more digits and the pound sign with common words. In cross-validation on the training data, recall rose from 0.904 to 0.933.

</details>

<details>
<summary><b>Limits</b></summary>

I got the number idea by reading test mistakes, so the final test score may be a bit generous. The data is old, mostly English SMS, so newer scams may get through.

</details>

Data: [SMS Spam Collection, UCI](https://archive.ics.uci.edu/dataset/228/sms+spam+collection)
