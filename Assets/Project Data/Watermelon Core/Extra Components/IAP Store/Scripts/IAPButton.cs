using System.Collections;
using System.Collections.Generic;
using TMPro;
using UnityEngine;
using UnityEngine.UI;

#if MODULE_IAP
using UnityEngine.Purchasing;
#endif

namespace Watermelon.IAPStore
{
    public class IAPButton : MonoBehaviour
    {
        [SerializeField] Image backImage;
        [SerializeField] Button button;
        [SerializeField] TMP_Text priceText;
        [SerializeField] GameObject loadingObject;

        [Space]
        [SerializeField] Sprite activeBackSprite;
        [SerializeField] Sprite unactiveBackSprite;

        [Space]
        [Tooltip("大于 0 时改为用星币购买，不再走真实内购")]
        [SerializeField] int coinsPrice;

        private ProductKeyType key;
        private ProductData product;

        private void Awake()
        {
            button.onClick.AddListener(OnButtonClicked);
        }

        public void Init(ProductKeyType key)
        {
            this.key = key;

            product = IAPManager.GetProductData(key);

            UpdateState();
        }

        private void UpdateState()
        {
            if (product != null)
            {
                loadingObject.SetActive(false);
                priceText.gameObject.SetActive(true);

                backImage.sprite = activeBackSprite;

                // 未接入真实支付，价格不再显示 "USD 0.00"，统一显示中文提示
                priceText.text = coinsPrice > 0 ? $"{coinsPrice} 星币" : "暂未开放";
            }
            else
            {
                SetDisabledState();
            }
        }

        private void SetDisabledState()
        {
            loadingObject.SetActive(true);
            priceText.gameObject.SetActive(false);

            backImage.sprite = unactiveBackSprite;
        }

        private void OnButtonClicked()
        {
            AudioController.PlaySound(AudioController.Sounds.buttonSound);

            if (coinsPrice > 0)
            {
                if (!CurrenciesController.HasAmount(CurrencyType.Coins, coinsPrice))
                {
                    FloatingMessage.ShowMessage("星币不够啦，再去闯一关吧");

                    return;
                }

                CurrenciesController.Substract(CurrencyType.Coins, coinsPrice);

                IAPStoreOffer offer = GetComponentInParent<IAPStoreOffer>();
                if (offer != null)
                {
                    offer.GrantByCoins();
                }
                else
                {
                    Debug.LogError("[IAP Store] 找不到礼包组件，无法发放奖励");
                }

                return;
            }

            IAPManager.BuyProduct(key);
        }
    }
}