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

        private ProductKeyType key;
        private ProductData product;

        // ---- 金币购买配置 ----
        // 白名单内的商品不走真实支付，改为消耗金币购买。
        // 价格直接改下面字典里的数字即可。
        private static readonly Dictionary<ProductKeyType, int> CoinPrices = new Dictionary<ProductKeyType, int>
        {
            { ProductKeyType.StarterPack, 500 },   // 新手礼盒：500 金币
            { ProductKeyType.PowerUpsPack, 300 },  // 图形礼盒：300 金币
        };

        private bool IsCoinPurchase => CoinPrices.ContainsKey(key);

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

                if (IsCoinPurchase)
                {
                    // 金币购买商品：显示所需金币数量
                    priceText.text = $"{CoinPrices[key]}金币";
                }
                else
                {
                    // 未接入真实支付，价格不再显示 "USD 0.00"，统一显示中文提示
                    priceText.text = "暂未开放";
                }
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

            if (IsCoinPurchase)
            {
                // 金币购买：走金币扣费流程，不经过 IAP 支付
                IAPManager.BuyProductWithCoins(key, CoinPrices[key]);

                return;
            }

            IAPManager.BuyProduct(key);
        }
    }
}